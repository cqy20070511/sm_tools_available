"""Offline quick-read tests. These exercise new prompts, not the curated guides."""
import json
import unittest
from copy import deepcopy

from app.narrative import ROOT, fallback, markdown


def novel(*items, restricted=False):
    rows, cards = [], []
    for n, (kind, text, *hint) in enumerate(items, 1):
        row = dict(id=f'R{n}', kind=kind, text=text)
        rows.append(row)
        if hint:
            cards.append(dict(row=row['id'], intent=hint[0]))
    return dict(key='', rows=rows, cards=cards,
                scope=dict(status='restricted' if restricted else 'unspecified',
                           evidence=rows[:1] if restricted else []),
                ranking=dict(case=None, tags=[dict(id='optimize')], low_evidence=True))


class NewProblemReading(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.methods = {m['id'] for m in json.loads((ROOT/'methods/catalog.json').read_text('utf-8-sig'))}

    def read(self, info):
        original = deepcopy(info)
        g = fallback(info)
        self.assertEqual(info, original)
        self.assertEqual(g, fallback(info))
        self.assertIn('演示数字不来自原题', g['notice'])
        self.assertGreaterEqual(len(g['parts']), 3)
        self.assertEqual(g['route'].split(' → '), [p['title'] for p in g['parts']])
        valid = {r['id'] for r in info['rows'] if r['kind'] not in ('optional', 'format')}
        for p in g['parts']:
            if p['method']:
                self.assertIn(p['method'], self.methods)
            if p['refs']:
                self.assertLessEqual(set(p['refs'].split('、')), valid)
            self.assertGreater(len(p['body']), 35)
        return g, markdown(dict(info, guide=g))

    def test_multiple_outputs_in_one_sentence_and_data_boundary(self):
        info = novel(('constraint', '只能使用附件中的数据。'),
                     ('context', '附件为各共享单车站点每小时的借还记录。'),
                     ('task', '请预测未来一周借车需求，并设计成本最低的调度方案。', 'predict'),
                     ('context', '每晚最多调运 50 辆。'),
                     ('optional', '可选问题，模拟水库蓄水。'),
                     ('task', '请提交一页建议书。', 'policy'), restricted=True)
        g, text = self.read(info)
        for token in ['借车', '10 加 4', '12 辆', '调入 2 辆', '50 辆', '建议书', '数据限用', '附件']:
            self.assertIn(token, text)
        self.assertNotIn('水库', text)
        self.assertEqual([p['method'] for p in g['parts']][1:3], ['time_series', 'flow'])
        self.assertEqual({p['refs'] for p in g['parts']}, {'R3'})

    def test_english_mechanism_respects_verbs_over_card_priority(self):
        g, text = self.read(novel(
            ('context', 'There are 15 years of hourly reservoir inflow data.'),
            ('task', 'Predict inflows next week.', 'predict'),
            ('task', 'Simulate storage under two release schedules.', 'optimize'),
            ('task', 'Recommend a plan keeping storage above 200 m3.', 'policy'),
            ('deliverable', 'Write a one-page memo to the mayor.')))
        for token in ['来水', '放水', '96', '92', '93', '200 m3', 'one-page memo']:
            self.assertIn(token, text)
        self.assertIn('R3', g['parts'][1]['refs'])
        self.assertIn('R4', g['parts'][-1]['refs'])
        self.assertNotIn('预算', text)

    def test_estimation_and_comparison_are_about_the_same_ballots(self):
        g, text = self.read(novel(
            ('task', 'Use only the provided data.', 'compare'),
            ('task', "Estimate each dancer's share of audience votes.", 'compare'),
            ('task', 'Compare two voting rules and recommend one.', 'policy'),
            ('deliverable', 'Submit a two-page memo to the producers.'), restricted=True))
        self.assertIn('小于 40%', text)
        self.assertIn('53.75%', text)
        self.assertIn('two-page memo', g['finish'])
        self.assertEqual([p['refs'] for p in g['parts']], ['R2', 'R2', 'R3'])

    def test_sensitivity_is_on_the_same_battery(self):
        g, text = self.read(novel(
            ('task', 'Model continuous-time discharge of a phone battery.', 'simulate'),
            ('task', 'Estimate time until empty and assess sensitivity to initial charge.', 'estimate')))
        self.assertIn('2.5 小时', text)
        self.assertIn('0.6 瓦时', text)
        self.assertIn('6 分钟', text)
        self.assertNotIn('水库', text)
        self.assertEqual(g['parts'][1]['method'], 'ode')

    def test_unknowns_and_markup_are_not_treated_as_evidence(self):
        g, text = self.read(novel(
            ('title', '2028 MCM Problem E'),
            ('context', '只有附件图例 ![a](u) <b>。目前没有提供问题。'),
            ('optional', '例如，预测下周降雨。'),
            ('format', '提交格式包括政策摘要页。')))
        self.assertIn('不能从这些文字里可靠地确定', text)
        self.assertNotIn('降雨', text)
        self.assertNotIn('![a]', text)
        self.assertNotIn('<b>', text)
        self.assertFalse(any(p['method'] or p['refs'] for p in g['parts']))
        self.read(novel())

    def test_explicit_prohibition_and_no_external_data(self):
        g, text = self.read(novel(
            ('constraint', 'Do not predict demand or use external data.'),
            ('task', 'Compare two designs for this panel.', 'predict'), restricted=True))
        self.assertIn('数据限用', text)
        self.assertNotIn('上期', text)
        self.assertFalse(any(p['method']=='time_series' for p in g['parts']))

    def test_cross_domain_examples_stay_grounded(self):
        for question, token in [
            ('Use the road network to choose locations for three ambulance depots.', '救护车'),
            ('请评估景区的游客管理政策，提出建议。', '拥堵时长'),
            ('Cluster the records using a small set of attributes.', '量尺'),
            ('Identify records at risk and estimate false alarms.', '漏判'),
            ('Identify spatial hotspots from historical records.', '相邻'),
            ('Estimate the unknown parameters from measurements.', '乘积'),
            ('Optimize budget allocation.', '两份乙'),
            ('请预测未来十年候鸟数量的变化并分析保护政策的影响。', '未来十年'),
            ('Predict monthly sales and optimize inventory.', '门店'),
            ('请预测医院下周门诊需求，安排门诊排班。', '预约'),
            ('Compare cost and time across plans.', '折算代价'),
        ]:
            with self.subTest(question=question):
                _, text = self.read(novel(('task', question)))
                self.assertIn(token, text)

    def test_bus_dispatch_even_when_middle_question_was_tagged_context(self):
        from app.problem import analyze
        info = analyze('城郊公交站的早高峰时常有人上不了车，公交公司只有三辆备用车。现有过去半年的逐站客流及天气记录。请预测下周各站点的分时需求，并估计预测误差。决定三辆备用车几点、从哪里出发，尽量减少未能上车的人数，同时限制额外里程。给调度员写一份简短建议，解释暴雨时怎样调整。')
        g, text = self.read(info)
        for token in ['三辆备用车', '20 人', '48 人', '甲、乙', '丙站', '提前到 7 点 15 分', '16 人', '暴雨', '调度员']:
            self.assertIn(token, text)
        self.assertIn('R4', g['parts'][2]['refs'])
        self.assertIn('R5', g['parts'][3]['refs'])
        self.assertEqual([p['method'] for p in g['parts']], ['queue', 'time_series', 'milp', 'robust'])
        self.assertNotIn('物资', text)

    def test_end_to_end_monthly_forecast(self):
        from app.problem import analyze
        info = analyze('从 2010 至 2025 年每月城市用电量和天气观测预测下一个季度用电量。'
                       '给出预测区间，并与季节性基准比较。向市政府提供一页备忘录。')
        self.assertFalse(info['key'])
        g, text = self.read(info)
        for token in ['用电量', '去年同期', '三个月', '97', '93 到 103', '天气', '一页备忘录']:
            self.assertIn(token, text)
        self.assertEqual(g['parts'][0]['method'], 'time_series')


if __name__ == '__main__':
    unittest.main()
