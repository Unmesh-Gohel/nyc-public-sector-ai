"""Restaurant Inspection Prioritizer: grade mix by borough and cuisine, plus a plain fix-it
checklist for the 10 most cited critical violations. Inputs: SoQL on 43nn-pn8j (see README)."""
import json, pathlib
H = pathlib.Path(__file__).parent
I = json.loads((H / "inputs.json").read_text())
SRC = (H / "build.py").read_text()
meta = {"window": I["window"], "code": SRC}
b = [{"boro": k, "a": v[0], "b": v[1], "c": v[2], "graded": sum(v), "c_pct": round(v[2] / sum(v) * 100, 1), "bc_pct": round((v[1] + v[2]) / sum(v) * 100, 1)} for k, v in I["boro"].items()]
(H / "out/boros.json").write_text(json.dumps({"rows": sorted(b, key=lambda r: -r["c_pct"]), "meta": meta}))
c = [{"cuisine": k, "graded": n, "c": I["cuisine_c"].get(k, 0), "c_pct": round(I["cuisine_c"].get(k, 0) / n * 100, 1)} for k, n in I["cuisine_all"].items()]
(H / "out/cuisines.json").write_text(json.dumps({"rows": sorted(c, key=lambda r: -r["c_pct"]), "meta": meta}))
# Plain fix-it lines drafted by Claude; Spanish and Chinese drafts need a native-speaking DOHMH reviewer.
FIX = {
 "06C": ("Food left open or exposed", "Cover and label all food. Store it 6 inches off the floor. Keep supplies away from raw meat and cleaning products.", "Cubra y etiquete toda la comida. Guárdela a 6 pulgadas del piso.", "所有食物都要盖好并贴标签,离地至少6英寸存放。"),
 "02G": ("Cold food not cold enough", "Keep cold food at 41 F or colder. Put a thermometer in every fridge and check it at open and at close.", "Mantenga la comida fría a 41 F o menos. Revise el termómetro al abrir y al cerrar.", "冷藏食物保持在41华氏度以下。开门和关门时都检查冰箱温度计。"),
 "06D": ("Surfaces not sanitized", "Wash, rinse and sanitize cutting boards and counters after each use and after touching raw meat.", "Lave, enjuague y desinfecte tablas y mesas después de cada uso.", "每次使用后,以及接触生肉后,都要清洗、冲净并消毒砧板和台面。"),
 "02B": ("Hot food not hot enough", "Hold hot food at 140 F or hotter. Check steam tables every 2 hours with a probe thermometer.", "Mantenga la comida caliente a 140 F o más. Revise cada 2 horas.", "热食保持在140华氏度以上。每2小时用探针温度计检查一次。"),
 "04L": ("Signs of mice", "Seal holes and gaps, store food in sealed bins, take out trash nightly, and use a licensed pest control company.", "Selle huecos, guarde la comida en envases cerrados y use un exterminador con licencia.", "堵住孔洞缝隙,食物放进密封箱,每晚倒垃圾,并请持证灭虫公司。"),
 "04N": ("Flies or other pests", "Keep doors closed or screened, clean drains weekly, and cover garbage at all times.", "Mantenga puertas cerradas, limpie los desagües cada semana y tape la basura.", "门保持关闭或装纱门,每周清洁下水道,垃圾桶随时加盖。"),
 "04A": ("No certified food manager on site", "At least one supervisor with a Food Protection Certificate must be on site whenever food is made. The course is free online from the Health Department.", "Debe haber un supervisor con Certificado de Protección de Alimentos. El curso en línea es gratis.", "营业时必须有一名持食品保护证书的主管在场。卫生局提供免费网上课程。"),
 "04H": ("Food contaminated or kept too long", "Throw out food that touched raw meat, fell on the floor, or passed its time limit. Keep raw meat below ready-to-eat food.", "Tire la comida contaminada o vencida. Guarde la carne cruda debajo de la comida lista.", "丢掉接触过生肉、掉在地上或超时的食物。生肉放在熟食下层。"),
 "05D": ("Hand sink not usable", "Every hand sink needs hot and cold water, soap and paper towels, and nothing stored in it.", "Cada lavamanos necesita agua caliente y fría, jabón y toallas, y nada guardado adentro.", "每个洗手池都要有冷热水、肥皂和擦手纸,池内不能放东西。"),
 "06F": ("Dirty wiping cloths", "Keep wiping cloths in a bucket of sanitizer between uses, and change the solution often.", "Guarde los trapos en un balde con desinfectante entre usos.", "抹布不用时泡在消毒液桶里,并经常更换消毒液。"),
}
v = [{"code": k, "cited": n, "official": d, "plain_name": FIX[k][0], "fix_en": FIX[k][1], "fix_es": FIX[k][2], "fix_zh": FIX[k][3]} for k, n, d in I["violations"]]
(H / "out/violations.json").write_text(json.dumps({"rows": v, "meta": meta}, ensure_ascii=False))
tot = {k: sum(r[k] for r in b) for k in ("graded", "c")}
print(tot, round(tot["c"] / tot["graded"] * 100, 1), sum(r["cited"] for r in v))
