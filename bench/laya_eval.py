"""Laya 中文意图分类评测（多配置对照）。

造之前查过（tool-survey，2026-12-09）：本机技能、技能库与市场均无覆盖；已装工具里只有
laya-apple 本身，它是被测对象，不提供批量评测入口。故自写本脚本。

用法：nice -n 10 <laya venv python> laya_eval.py <model> <bare|desc> <out.json>
"""
import json, statistics, sys, time
from laya_apple import Laya

LABELS = ["查询物流", "申请退款", "投诉", "修改地址", "催发货", "闲聊"]
DESC = {
    "查询物流": "询问包裹当前在哪里、配送进度或投递状态",
    "申请退款": "要求退回钱款、退货退款，或取消订单并退款",
    "投诉": "表达不满、指责商品或服务有问题、要求赔偿或举报",
    "修改地址": "要求更改收货地址、收件人姓名或联系电话",
    "催发货": "催促卖方尽快发货，或询问何时能发出",
    "闲聊": "问候、致谢、咨询店铺信息等与具体订单无关的话",
}

CASES = [
    ("我的包裹到哪了", "查询物流"), ("帮我看下订单 8821 的物流", "查询物流"),
    ("快递显示已签收但我没收到", "查询物流"), ("这个单号现在在哪个城市", "查询物流"),
    ("东西寄出来了吗，走到哪一步了", "查询物流"), ("物流三天没更新了，是不是卡住了", "查询物流"),
    ("麻烦查一下我上周买的那件衣服的配送进度", "查询物流"), ("我的快递被放到驿站了，怎么取", "查询物流"),
    ("订单显示已发货，可一直查不到轨迹", "查询物流"), ("请问预计什么时候能送到", "查询物流"),
    ("我要退款", "申请退款"), ("这个东西不想要了，能退钱吗", "申请退款"),
    ("申请退货退款，怎么操作", "申请退款"), ("收到货是坏的，我要退", "申请退款"),
    ("拍错了，帮我取消订单并退款", "申请退款"), ("退款多久能到账", "申请退款"),
    ("我只退其中一件，可以吗", "申请退款"), ("商品和描述不符，我要退全款", "申请退款"),
    ("已经寄回去了，退款还没到", "申请退款"), ("这个订单能原路退回吗", "申请退款"),
    ("我要投诉快递员态度差", "投诉"), ("客服一直不回我，太过分了", "投诉"),
    ("这已经是第三次发错货了，必须给个说法", "投诉"), ("你们这是欺诈，我要举报", "投诉"),
    ("包裹被拆过，东西少了", "投诉"), ("送货上门从来不打电话，直接扔门口", "投诉"),
    ("我要求赔偿，不然就找消协", "投诉"), ("服务太差了，我要投诉这家店", "投诉"),
    ("承诺四十八小时发货，结果一周都没动", "投诉"), ("收到的商品有异味，怀疑是假货", "投诉"),
    ("地址填错了，能改吗", "修改地址"), ("帮我改一下收货地址", "修改地址"),
    ("我要把收货人电话换成另一个", "修改地址"), ("订单还没发货，地址能改成公司吗", "修改地址"),
    ("之前填的小区写错了，改到隔壁小区", "修改地址"), ("收货地址要换到老家，麻烦处理", "修改地址"),
    ("能不能改收件人姓名", "修改地址"), ("地址里的门牌号少写了一位", "修改地址"),
    ("我搬走了，快递别寄老地方", "修改地址"), ("换个地址，费用我自己承担", "修改地址"),
    ("什么时候发货", "催发货"), ("下单两天了还没发，催一下", "催发货"),
    ("能不能今天发出", "催发货"), ("我着急用，麻烦尽快安排", "催发货"),
    ("预售说七天，现在第八天了", "催发货"), ("麻烦催催仓库，我需要这周到手", "催发货"),
    ("还没发货的话我就取消了", "催发货"), ("订单一直显示待发货", "催发货"),
    ("帮我加急处理一下发货", "催发货"), ("明天能发出来吗", "催发货"),
    ("你好", "闲聊"), ("你们几点下班", "闲聊"), ("这个店开了多久了", "闲聊"),
    ("谢谢，辛苦了", "闲聊"), ("有没有优惠券", "闲聊"), ("你们支持开发票吗", "闲聊"),
    ("客服是真人吗", "闲聊"), ("我想加盟你们，怎么联系", "闲聊"),
    ("周末客服在线吗", "闲聊"), ("你们公司在哪里", "闲聊"),
]


def main():
    model, mode, out = sys.argv[1], sys.argv[2], sys.argv[3]
    criteria = DESC if mode == "desc" else LABELS
    question = {"intent": {"type": "choice",
                           "instructions": "用户这句话的意图属于哪一类？",
                           "criteria": criteria}}
    t0 = time.time()
    laya = Laya.from_pretrained(model, device="gpu", dtype="float16")
    load_s = time.time() - t0
    rows, lat = [], []
    t_start = time.time()
    for text, expect in CASES:
        r = laya.predict(context=text, questions=question).to_dict()
        ans = r["answers"]["intent"]
        probs = ans["probabilities"]
        top = ans["choice"]
        second = max((k for k in probs if k != top), key=lambda k: probs[k])
        lat.append(r["runtime"]["latency_ms"])
        rows.append({"text": text, "expect": expect, "top": top, "p": round(probs[top], 3),
                     "second": second, "p2": round(probs[second], 3),
                     "ok1": top == expect, "ok2": expect in (top, second)})
    n = len(rows)
    res = {"model": model, "mode": mode, "cases": n,
           "top1": sum(r["ok1"] for r in rows) / n, "top2": sum(r["ok2"] for r in rows) / n,
           "load_s": round(load_s, 2), "wall_s": round(time.time() - t_start, 1),
           "mean_ms": round(statistics.mean(lat)), "p50_ms": round(statistics.median(lat)),
           "p95_ms": sorted(lat)[int(n * 0.95) - 1],
           "per_class": {lab: f"{sum(r['ok1'] for r in rows if r['expect'] == lab)}/"
                                f"{sum(1 for r in rows if r['expect'] == lab)}" for lab in LABELS},
           "rows": rows}
    print(f"{model} [{mode}] top1={res['top1']:.1%} top2={res['top2']:.1%} "
          f"p50={res['p50_ms']}ms p95={res['p95_ms']}ms wall={res['wall_s']}s")
    print("  per class:", res["per_class"])
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
