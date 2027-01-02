"""Use one mean per independently sampled unit. Never infer unit labels."""
from collections import defaultdict
from statistics import mean


def labels(table, column):
    if column not in table.names:
        raise ValueError("cluster")
    values = table.column(column)
    if any(not v or len(v)>120 or not v.isprintable() for v in values):
        raise ValueError("cluster_label")
    return values


def check(table, report, column, stratum):
    s = report["settings"]
    if (not isinstance(column,str) or s["method"] not in ("mean","compare")
            or column in (s["origin"]["identifier"], s["value"], s["unit"], s["group"], stratum)):
        raise ValueError("cluster")
    labels(table,column)


def membership(table, fresh, lock, accepted):
    """Guard against overlap even on excluded rows. Group membership must be stable."""
    rule = lock["rule"]
    column = rule["cluster"]
    names = labels(fresh,column)
    if set(names).intersection(labels(table,column)):
        raise ValueError("cluster_overlap")
    group = lock["settings"]["group"]
    by_id = {}
    for field in (group,rule["stratum"]):
        if not field:
            continue
        by_id.clear()
        for name,category in zip(names,fresh.column(field)):
            if not category or by_id.setdefault(name,category) != category:
                raise ValueError("cluster_cross")
    cells = defaultdict(list)
    for i,_,_ in accepted:
        cells[names[i-1]].append(i)
    return list(cells.items())


def aggregate(plan):
    readings = {i:(g,x) for i,g,x in plan["accepted"]}
    rows, evidence = [], []
    for name,indices in plan["membership"]:
        value = mean(readings[i][1] for i in indices)
        g = readings[indices[0]][0]
        rows.append((indices[0],g,value))
        evidence.append(dict(label=name,group=g,rows=indices,mean=str(value)))
    return rows,evidence


def estimate(rows,groups):
    """Return the equal-unit estimate, and the means in the frozen group order."""
    if not groups:
        return dict(estimate=str(mean(x for _,_,x in rows)))
    means = [mean(x for _,g,x in rows if g==label) for label in groups]
    return dict(estimate=str(means[1]-means[0]),group_means=list(map(str,means)))
