import json, statistics, sys, time
from laya_apple import Laya

INTENTS = ["查询物流", "申请退款", "修改订单", "发票问题", "产品咨询", "投诉", "账号问题", "闲聊"]

CRITERIA = {
 "查询物流": "询问包裹位置、配送进度、是否签收、快递多久没动",
 "申请退款": "要求退货、退款、退钱，或询问退款到账、退货运费",
 "修改订单": "要求改地址、改电话、改颜色规格、取消订单、加备注",
 "发票问题": "开发票、发票抬头、增值税发票、电子发票、报销凭证",
 "产品咨询": "询问产品功能、参数、防水、快充、保修、门店",
 "投诉": "表达不满、要求投诉、找领导、反映服务态度",
 "账号问题": "登录不上、改绑手机号、账号冻结、验证码、注销账号",
 "闲聊": "寒暄、道谢、无明确诉求的闲聊",
}

INTENT_ITEMS = [
 ("我的快递到哪了？", "查询物流"),
 ("包裹显示已签收，但我根本没收到", "查询物流"),
 ("帮我查一下订单的物流信息", "查询物流"),
 ("快递三天没动了，是不是丢了", "查询物流"),
 ("想查一下上个月的订单记录", "查询物流"),
 ("这个能不能退货，我想退钱", "申请退款"),
 ("我买错了，想退款", "申请退款"),
 ("收到的商品有破损，我要退", "申请退款"),
 ("退货运费谁出", "申请退款"),
 ("我申请退款三天了还没到账", "申请退款"),
 ("麻烦把收货地址改成公司", "修改订单"),
 ("下单后还能改颜色吗", "修改订单"),
 ("我要取消刚才的订单", "修改订单"),
 ("收货人电话写错了，能改吗", "修改订单"),
 ("帮我加一个备注，放门口", "修改订单"),
 ("发票什么时候能开出来", "发票问题"),
 ("能不能开增值税专用发票", "发票问题"),
 ("发票抬头写错了，要重开", "发票问题"),
 ("电子发票发我邮箱", "发票问题"),
 ("公司报销需要发票，怎么弄", "发票问题"),
 ("这个型号支持多少瓦快充", "产品咨询"),
 ("你们的耳机防水吗", "产品咨询"),
 ("这款和上一代有什么区别", "产品咨询"),
 ("你们有线下门店吗", "产品咨询"),
 ("这个套餐包含几年保修", "产品咨询"),
 ("客服态度太差了，我要投诉", "投诉"),
 ("我要找你们领导反映问题", "投诉"),
 ("第二次了还没解决，太失望了", "投诉"),
 ("我要投诉快递员", "投诉"),
 ("说好的赠品没发，很生气", "投诉"),
 ("我登录不上，密码一直提示错误", "账号问题"),
 ("手机号换了，怎么改绑", "账号问题"),
 ("账号被冻结了怎么办", "账号问题"),
 ("验证码收不到", "账号问题"),
 ("怎么注销账号", "账号问题"),
 ("在吗", "闲聊"),
 ("你好呀，随便看看", "闲聊"),
 ("今天天气不错", "闲聊"),
 ("谢谢，没问题了", "闲聊"),
 ("你们几点下班", "闲聊"),
]

URGENT_ITEMS = [
 ("我现在就要，能不能马上处理", True),
 ("今天之内必须给我答复", True),
 ("尽快，明天之前也行", True),
 ("立刻退款，不然我就投诉", True),
 ("能不能在这个小时内回复", True),
 ("马上给我转人工", True),
 ("今晚之前要结果", True),
 ("请立即停止发货", True),
 ("现在就给我查", True),
 ("今天下班前给个说法", True),
 ("越快越好", True),
 ("不急，这周内都可以", False),
 ("有空的时候帮我看一下", False),
 ("下个月再处理也没关系", False),
 ("我明天再来问", False),
 ("什么时候都行，先排着", False),
 ("不着急，你慢慢来", False),
 ("下周再联系我", False),
 ("这两天有空再说", False),
 ("过几天我再来看", False),
]

def load(mid):
    return Laya.from_pretrained(mid, device="gpu")

def run(mid):
    t0 = time.time()
    m = load(mid)
    rows = []
    for text, gold in INTENT_ITEMS:
        t = time.perf_counter()
        r = m.predict(context=text, questions={"intent": {"type": "choice",
            "instructions": "用户这句话属于哪一类诉求？", "criteria": CRITERIA}})
        ms = (time.perf_counter() - t) * 1000
        a = r.to_dict()["answers"]["intent"]
        rows.append(("intent", text, gold, a["choice"], a.get("answer_confidence", a.get("confidence")), ms))
    for text, gold in URGENT_ITEMS:
        t = time.perf_counter()
        r = m.predict(context=text, questions={"urgent": {"type": "noul",
            "instructions": "用户是否要求当天内或立即处理？",
            "criteria": {"true": "要求今天之内、马上、尽快、立刻处理或答复", "false": "不着急，可以以后处理"}}})
        ms = (time.perf_counter() - t) * 1000
        a = r.to_dict()["answers"]["urgent"]
        pred = a["noul"] >= 0.5
        conf = a["noul"] if pred else 1 - a["noul"]
        rows.append(("urgent", text, gold, pred, conf, ms))
    return rows, time.time() - t0

def report(mid, rows, wall):
    print(f"\n=== {mid}  wall={wall:.1f}s  items={len(rows)}")
    for task in ("intent", "urgent"):
        sub = [r for r in rows if r[0] == task]
        ok = sum(1 for r in sub if r[2] == r[3])
        lat = sorted(r[5] for r in sub)
        mc = statistics.mean([r[4] for r in sub if r[2] == r[3]] or [0])
        mw = statistics.mean([r[4] for r in sub if r[2] != r[3]] or [0])
        print(f"{task}: acc={ok}/{len(sub)}={ok/len(sub):.1%}  p50={lat[len(lat)//2]:.0f}ms p95={lat[int(len(lat)*0.95)]:.0f}ms  "
              f"conf(correct)={mc:.2f} conf(wrong)={mw:.2f}")
        if task == "intent":
            from collections import Counter
            miss = Counter(r[2] for r in sub if r[2] != r[3])
            print("  missed gold classes:", dict(miss))
            for r in sub:
                if r[2] != r[3]:
                    print(f"   x {r[1]}  gold={r[2]} pred={r[3]} conf={r[4]:.2f}")
        else:
            for r in sub:
                if r[2] != r[3]:
                    print(f"   x {r[1]}  gold={r[2]} pred={r[3]} conf={r[4]:.2f}")

if __name__ == "__main__":
    for mid in sys.argv[1:]:
        rows, wall = run(mid)
        report(mid, rows, wall)
