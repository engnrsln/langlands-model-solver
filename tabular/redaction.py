"""Small, closed vocabulary for local table summaries. No user strings copied."""
from fractions import Fraction

from . import replay
from .methods import CATALOG


def summary(table, report, language):
    """Replay against the loaded snapshot. Counts refer to rows, never people."""
    replay(table, report)
    en = language == "en"

    def t(tr, english):
        return english if en else tr

    method = report["settings"]["method"]
    result = report["result"]
    n = result["count"]
    lines = [t("Ayıklanmış özet", "Redacted summary") + " · " + CATALOG[method].labels[en]]
    days = len(result["repeated"]["days"]) if "repeated" in result else n
    if days < 10 and "repeated" in result:
        lines.append(t("10 farklı günden az veri var. Bulgu gizlendi.",
                       "Fewer than 10 observed days. Finding withheld."))
    elif n < 10 or any(size < 10 for _, size, _ in result.get("groups", [])):
        lines.append(t("Toplamda veya bir grupta 10 satırdan az veri var. Bulgu gizlendi.",
                       "Fewer than 10 eligible rows overall or in a group. Finding withheld."))
    else:
        band = "10–99" if n < 100 else "100–999" if n < 1000 else "1000+"
        lines.append(t("Hesaba katılan satırlar", "Rows used") + " · " + band)
        if report["excluded"]:
            lines.append(t("Bazı satırlar dışlandı. Sonuç değişebilir.",
                           "Some rows were excluded. This can change the result."))
        if method in ("association", "trend"):
            if method == "trend":
                if "repeated" in result:
                    lines.append(t("Her gözlenen günün ortalamasına eşit ağırlık verildi.",
                                   "Each observed day mean has equal weight."))
                    if Fraction(result["slope"])*Fraction(result["repeated"]["row_slope"]) < 0:
                        lines.append(t("Ölçümler eşit ağırlık alınca yön tersine dönüyor.",
                                       "Equal weighting of readings reverses the direction."))
                if result["span_days"] + 1 > days:
                    lines.append(t("Bazı günlerde ölçüm yok. Yön yalnızca gözlenen günlere ait.",
                                   "Some days lack readings. Direction covers observed days only."))
                sign = Fraction(result["slope"])
                if "comparison" in result:
                    other = Fraction(result["comparison"]["slope"])
                    if sign*other < 0 or (sign == 0) != (other == 0):
                        lines.append(t("İki yöntem yön konusunda uyuşmuyor.",
                                       "The methods disagree on direction."))
                label = t("Zamana göre çizilen doğrunun eğimi", "Slope of the fitted time trend")
            else:
                sign = result["rank_products"][0]
                label = t("Sıra ilişkisi", "Rank correlation")
            direction = (t("pozitif", "positive") if sign > 0 else
                         t("negatif", "negative") if sign < 0 else t("sıfır", "zero"))
            lines.append(label + " · " + direction)
        elif method == "compare":
            lines.append(t("Grup ortalamaları eşit.", "The group means are equal.")
                         if not Fraction(result["difference"]) else
                         t("Grup ortalamaları farklı. Grup adları ve farkın yönü gizlendi.",
                           "The group means differ. Group names and direction are withheld."))
        elif method == "range":
            lines.append(t("Ölçümler aynı.", "All readings are equal.")
                         if result["low"] == result["high"] else
                         t("Ölçümler değişiyor.", "Readings vary."))
        elif method in ("mean", "median", "summary", "distribution", "pooled"):
            if method == "pooled":
                delta = Fraction(result["pooled"]) - Fraction(result["mean"])
                label = t("Toplamların oranı, satır oranlarının ortalamasına göre",
                          "Ratio of totals compared with the mean of row ratios")
            else:
                delta = Fraction(result["mean"]) - Fraction(result["median"])
                label = t("Ortalama, ortancaya göre", "Mean compared with median")
            relation = (t("daha yüksek", "higher") if delta > 0 else
                        t("daha düşük", "lower") if delta < 0 else t("eşit", "equal"))
            lines.append(label + " · " + relation)
    lines.extend([
        t("Yalnızca seçili kayıtları betimler. Nedensellik, tahmin veya kanıt sunmaz.",
          "Describes selected records only. No causal conclusion, forecast or proof."),
        t("Bağlam ve ölçüm değerleri çıkarıldı. Bu özet yeniden hesaplanamaz.",
          "Context and measurement values omitted. This summary cannot be replayed."),
        t("Satırlar aynı kişiye ait olabilir. Anonimlik garanti edilmez. Paylaşmadan önce izni ve tanınma riskini kontrol et.",
          "Rows may concern the same person. Anonymity is not guaranteed. Check permission and identification risk before sharing.")
    ])
    return "\n".join(lines) + "\n"
