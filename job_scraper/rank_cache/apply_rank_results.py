"""One-off: write /rank results back into job_scraper/seen_jobs.json (2026-07-25).
Ranked entries get status=ranked + rank_score/rank_verdict/rank_date (additive fields).
Fetch-expired entries get status=expired. All other fields untouched.
"""
import json, io

PATH = "job_scraper/seen_jobs.json"
DATE = "2026-07-25"

RANKED = {
    "https://hr.meitu.com/jobCampus/4ff61c46-af47-40e8-afde-799e85b5b9f4": (89.0, "Strong Fit"),
    "https://m.bosszhipin.com/job_detail/c3e8173886ac1fdc03B50tW8E1VY.html": (88.2, "Strong Fit"),
    "http://mp.weixin.qq.com/s?__biz=Mzg4NDY1NDU1OA==&mid=2247505720&idx=2&sn=5f7ed35e842a53c67088c41134d5abce": (88.0, "Strong Fit"),
    "https://zhaopin.meituan.com/web/position/detail?jobUnionId=4177333170&highlightType=campus": (87.7, "Strong Fit"),
    "http://mp.weixin.qq.com/s?__biz=Mzg3Mzg5MjY3Nw==&mid=2247494541&idx=5&sn=483ae6747bf793f711189ef98ca31819": (87.4, "Strong Fit"),
    "https://www.zhipin.com/job_detail/fbf92d5689b601820nR92ti_FVtS.html": (87.1, "Strong Fit"),
    "https://m.zhipin.com/job_pk/401e672aad47fc451Hx739q0E1pR/fd8c332a3e91ed7c03V509y9GVpZ.html": (86.8, "Strong Fit"),
    "http://mp.weixin.qq.com/s?__biz=MzkxNjQ1NTkwNg==&mid=2247485005&idx=1&sn=e4381023e319c80b4267405a9e35f3d3": (86.6, "Strong Fit"),
    "https://jobs.bytedance.com/campus/m/position/detail/7614101541064050949": (84.3, "Strong Fit"),
    "https://www.nowcoder.com/jobs/detail/406166": (82.8, "Strong Fit"),
    "https://www.sohu.com/a/827237605_121119001": (81.9, "Strong Fit"),
    "http://mp.weixin.qq.com/s?__biz=Mzg4NDY1NDU1OA==&mid=2247506391&idx=2&sn=9bb2630bc8878b43ffa1c4945453298f": (81.1, "Strong Fit"),
    "https://www.zhipin.com/job_detail/db584d474df6824d0nVy2dW4EFBY.html": (79.3, "Strong Fit"),
    "http://mp.weixin.qq.com/s?__biz=MzIwMTc4ODE0Mw==&mid=2247702904&idx=4&sn=533e23bc6bd815bea4ad969ca71cd1f4": (76.7, "Strong Fit"),
    "https://www.sohu.com/a/738554421_121119001": (71.5, "Good Fit"),
    "https://jobs.bytedance.com/campus/m/position/detail/7606177197707790645": (70.4, "Good Fit"),
    "https://jobs.bytedance.com/campus/m/position/detail/7629679699232655621": (63.1, "Good Fit"),
}

EXPIRED = [
    "https://www.wondercv.com/xiaozhao/biomap-atlas-2027-shenzhen-5889-8dd004/",
    "https://m.zhipin.com/job_detail/5601b723e84f21ca03B93N-0GVBY.html",
    "https://www.nowcoder.com/jobs/detail/360117",
    "https://www.shixiseng.com/intern/inn_mygkrhd0bxxf",
    "https://www.shixiseng.com/intern/inn_pwunuvny64uc",
    "https://www.shixiseng.com/intern/inn_1oeiqdthap5v",
    "https://m.zhipin.com/job_detail/05822279f66485301HN809W8ElJY.html",
    "https://www.nowcoder.com/jobs/detail/401141",
    "https://www.ncss.cn/student/jobs/56jGrbkHPqH5Pt99yUJ5EQ/detail.html",
    "https://www.zhipin.com/job_detail/1c3f12b5b78b0f0303xy2tS6GVtW.html",
    "https://www.zhipin.com/job_detail/b5cf4ddefc29b7c31XJ429-6FFBQ.html",
    "https://www.shixiseng.com/intern/inn_j6hjvaxqdudj",
    "https://www.nowcoder.com/jobs/detail/412911",
    "https://www.zhipin.com/job_detail/35c2e88ca906853503V529i7EFNZ.html",
    "https://m.zhipin.com/zhaopin/f7fb7b4782404e890HN709u1/",
    "https://www.zhipin.com/job_detail/c060bcfb196b35f01H172t65FVBU.html",
    "https://www.zhipin.com/job_detail/f38df661a530cfc303F52dy_FFNY.html",
    "https://www.nowcoder.com/jobs/detail/434848",
    "https://www.zhipin.com/job_detail/b00eeecce565e4de03V92dy9FlFT.html",
]

with io.open(PATH, encoding="utf-8") as f:
    data = json.load(f)
seen = data["seen"]

def find(key):
    if key in seen:
        return key
    alt = key.replace("&", "&amp;")
    if alt in seen:
        return alt
    return None

misses, ranked_n, expired_n = [], 0, 0
for key, (score, verdict) in RANKED.items():
    k = find(key)
    if not k:
        misses.append(("ranked", key)); continue
    e = seen[k]
    e["status"] = "ranked"
    e["rank_score"] = score
    e["rank_verdict"] = verdict
    e["rank_date"] = DATE
    ranked_n += 1

for key in EXPIRED:
    k = find(key)
    if not k:
        misses.append(("expired", key)); continue
    seen[k]["status"] = "expired"
    expired_n += 1

with io.open(PATH, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"ranked written: {ranked_n}/{len(RANKED)}; expired written: {expired_n}/{len(EXPIRED)}")
if misses:
    print("MISSES:")
    for kind, k in misses:
        print(" ", kind, k)
from collections import Counter
print(Counter(v["status"] for v in seen.values()))
