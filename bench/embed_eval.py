import json, math, sys, time, urllib.request

BASE = "http://127.0.0.1:11434"
INSTR = "给定一个查询，找出能回答该查询的段落"

PASSAGES = [
 ("p01", "顺丰快递单号 SF1234567890 显示包裹已到达杭州转运中心，预计明天下午派送。"),
 ("p02", "退货需要在签收后七天内申请，商品保持完好，运费由买家承担。"),
 ("p03", "增值税专用发票需要提供公司名称、税号和开户行信息，三个工作日内开具。"),
 ("p04", "这款耳机支持 IP68 防水，单次充电续航八小时，充电盒可再提供二十四小时。"),
 ("p05", "账号被冻结通常是因为异地登录，可通过手机验证码自助解冻。"),
 ("p06", "混合专家模型在每次推理时只激活少数专家，因此总参数量大但计算量小。"),
 ("p07", "周末的西湖游客很多，建议早上七点前到断桥，人少光线也好。"),
 ("p08", "这份合同约定违约金为合同总额的百分之二十，超过部分不受法律支持。"),
 ("p09", "宝宝的辅食建议六个月以后添加，先从强化铁的米粉开始。"),
 ("p10", "股票的回撤是指从最高点下跌的幅度，用来衡量策略的风险。"),
 ("p11", "公司年会定在十二月二十日晚上六点，地点是滨江酒店三楼宴会厅。"),
 ("p12", "如果收到破损商品，请在四十八小时内上传照片并申请售后。"),
 ("p13", "电子发票可以在订单详情页自行下载，也可以发送到指定邮箱。"),
 ("p14", "修改收货地址只能在发货前操作，发货后需要联系快递员改派。"),
 ("p15", "投诉处理时限为三个工作日，超时未解决可以升级到平台客服。"),
 ("p16", "验证码收不到时，先检查短信拦截记录，再尝试语音验证码。"),
 ("p17", "Python 的列表推导式比 for 循环追加更快，也更易读。"),
 ("p18", "跑步时心率控制在最大心率的六成到七成，属于有氧区间。"),
 ("p19", "这家店的双拼饭分量足，中午十二点前不用排队。"),
 ("p20", "模型量化会把权重从十六位压到四位，显存占用降到约三分之一。"),
]

QUERIES = [
 ("q01", "我的包裹现在到哪儿了", "p01"),
 ("q02", "东西不想要了怎么退钱", "p02"),
 ("q03", "开公司抬头的发票要什么资料", "p03"),
 ("q04", "耳机能戴着游泳吗", "p04"),
 ("q05", "登录不上提示账号异常怎么办", "p05"),
 ("q06", "为什么大模型参数多但跑得快", "p06"),
 ("q07", "杭州哪里适合早上去逛", "p07"),
 ("q08", "违约金最多能约定多少", "p08"),
 ("q09", "几个月的宝宝可以吃米粉", "p09"),
 ("q10", "怎么衡量基金跌得狠不狠", "p10"),
 ("q11", "年会在哪里办", "p11"),
 ("q12", "收到的东西碎了找谁", "p12"),
 ("q13", "报销用的凭证去哪拿", "p13"),
 ("q14", "还没发货能改地址吗", "p14"),
 ("q15", "投诉多久给回复", "p15"),
 ("q16", "收不到短信验证码", "p16"),
 ("q17", "Python 怎么写列表更快", "p17"),
 ("q18", "跑步心率多少合适", "p18"),
 ("q19", "中午吃饭去哪儿不排队", "p19"),
 ("q20", "四比特量化省多少显存", "p20"),
]

def embed(model, texts, instruction=None):
    payload = {"model": model, "input": texts}
    if instruction: payload["instruction"] = instruction
    req = urllib.request.Request(BASE + "/api/embed", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=600))["embeddings"]

def cos(a, b):
    return sum(x*y for x, y in zip(a, b)) / (math.sqrt(sum(x*x for x in a)) * math.sqrt(sum(y*y for y in b)))

def evaluate(model, use_instr):
    t0 = time.perf_counter()
    pe = embed(model, [p for _, p in PASSAGES])
    t_pass = time.perf_counter() - t0
    t1 = time.perf_counter()
    qe = embed(model, [q for _, q, _ in QUERIES], INSTR if use_instr else None)
    t_q = time.perf_counter() - t1
    hits1 = 0; rr = 0.0
    misses = []
    for (qid, q, gold), qv in zip(QUERIES, qe):
        scores = sorted(((cos(qv, pv), pid) for (pid, _), pv in zip(PASSAGES, pe)), reverse=True)
        rank = next(i for i, (_, pid) in enumerate(scores, 1) if pid == gold)
        hits1 += rank == 1
        rr += 1 / rank
        if rank != 1: misses.append((q, gold, scores[0][1], rank))
    n = len(QUERIES)
    print(f"{model} instr={use_instr}: recall@1={hits1}/{n}={hits1/n:.0%} MRR={rr/n:.3f} "
          f"dims={len(pe[0])} embed20={t_pass*1000:.0f}ms query20={t_q*1000:.0f}ms "
          f"per_query={t_q/n*1000:.0f}ms")
    for m in misses: print("   miss:", m)
    return hits1/n

for model in ["qwen3-embedding:0.6b", "qwen3-embedding:8b"]:
    for instr in (False, True):
        try:
            evaluate(model, instr)
        except Exception as e:
            print(f"{model} instr={instr}: ERROR {e}")
