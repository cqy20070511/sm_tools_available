'use strict';
const assert=require('node:assert/strict');
const core=require('../app/web/acceptance-core.js');
const m=(id='random_forest')=>({id,title:id,theory:{ask:['复算?','验证?','结论?'],check:'test'}});
const f=(name,text)=>({name,text});
const has=(rows,s,status)=>rows.some(x=>x.title.includes(s)&&(!status||x.status===status));
const a=core.scan([
 f('code.py','X = sc.fit_transform(df)\ntrain_test_split(X)\nmodel.fit(X_test,y_test)\nrng = np.random.default_rng(4)'),
 f('result.csv','id,split,y_true,y_pred,baseline,probability,date\nA,train,9,9,9,0.6,2026-11-01\nB,test,1,3,1,0.6,2026-05-01\nA,test,2,2,2,1.5,2026-12-01'),
 f('summary.md','RMSE = 0.05\nMAE = 1.00\n![plot](chart.svg)'),
],m('arima'));
for(const t of ['训练与留出时间','训练与留出样本','RMSE 未对上','预处理','拟合调用','概率列','基准比较','时序问题'])assert(has(a,t,'review'),t);
assert(has(a,'MAE 与','ok'));
assert(has(a,'图表引用','gap'));
assert.equal(a.find(t=>t.title.includes('概率列')).where,'result.csv · 第 4 行');
assert(a.find(t=>t.title.includes('按行复算')).detail.includes('RMSE 1.414214'));
assert.equal(core.splitRows('a,b\n"c,d",f\n"x\ny",z\nb,d')[3].at,5);
assert.throws(()=>core.splitRows('a,b\n"bad'));
const scan=(s,id,opt)=>core.scan([f('x.csv',s)],m(id),opt);
assert(has(scan('y_true,y_pred\n1,3\n1,NaN'),'配对不完整','gap'));
assert(has(scan('a,b\n1,2,3'),'列数不齐','error'));
assert(has(scan('a,a\n1,2'),'表头','review'));
assert(has(scan('a,b\n1,2\n1,2'),'相同的记录','review'));
assert(has(scan('weight\n.4\n.5','entropy'),'权重归一','review'));
assert(has(scan('weight\n.4\n.6','ahp'),'权重归一','ok'));
assert(has(scan('weight\n-1','dijkstra'),'负边','review'));
assert(has(scan('capacity,flow\n7,10','max_flow'),'越界','review'));
assert(!has(scan('split,y_true,y_pred\ntrain,0,1'),'按行复算'));
assert(has(scan('现实,估计\n1,1','ols',{y:'现实',pred:'估计'}),'按行复算'));
assert(has(core.scan([f('preds.json','[{"actual":4,"prediction":3}]'),f('metrics.json','{"MAE":1.00}')],m()),'MAE 与','ok'));
assert(has(core.scan([f('y.jsonl','{"真实值":"红","预测值":"蓝"}\n{"真实值":"蓝","预测值":"蓝"}'),f('论文.md','准确率为50%')],m()),'Accuracy 与','ok'));
assert(has(core.scan([f('a.ipynb','{"cells":[{"cell_type":"code","source":"clf.fit(X_test, y_test)"}]}')],m()),'拟合调用','review'));
assert(has(core.scan([f('a.json','[')],m()),'无法完整解析','gap'));
for(const id of ['topsis','markov','ga','pso','simulated_annealing','aco','nsga2','heuristic','bayes_opt','simulation_optimization','nonlinear']){
 const s=core.spec(id);
 assert(has(scan(s.fields+'\n'+s.example,id),s.name+'已核对','ok'),id);
 const skill=core.methodChecks({...m(id),theory:{title:id,steps:[],ask:[]}});
 assert(skill.includes(s.fields)&&skill.includes(s.help),id);
}
assert(has(scan('D+,D-,贴近度\n3,1,0.75','topsis'),'贴近度需复核','review'));
assert(has(scan('D+,D-,贴近度\n3,1,25%','topsis'),'贴近度已核对','ok'));
assert(!has(scan('score,d_plus,d_minus\n0.75,3,1','topsis'),'TOPSIS 贴近度'));
assert(!has(scan('d_plus,d_minus,closeness\n3,1,0.75','pca'),'TOPSIS 贴近度'));
for(const bad of ['0,0,0','-1,3,1','1,2,','nan,1,0.8'])assert(has(scan('d_plus,d_minus,closeness\n'+bad,'topsis'),'贴近度需复核','review'));
assert(has(scan('matrix_id,from_state,to_state,probability\n0,A,A,0.5\n0,A,B,0.5\n1,A,A,1','markov'),'转移概率行和已核对','ok'));
assert(has(scan('起点,终点,转移概率\nA,B,90%\nB,A,100%','markov'),'转移概率行和需复核','review'));
for(const bad of ['A,B,0.5\nA,B,0.5','A,A,1.1\nA,B,-0.1','A,B,NaN','A,,1']){
 assert(has(scan('from_state,to_state,probability\n'+bad,'markov'),'转移概率行和需复核','review'));
}
assert(!has(scan('from,to,distance\nA,B,1','markov'),'转移概率行和'));
assert(!has(scan('from,to,probability\nA,B,0.1','dijkstra'),'转移概率行和'));
const hdr='seed,iteration,direction,best_so_far\n';
assert(has(scan(hdr+'1,10,min,1\n2,10,max,8\n1,2,min,2\n2,2,max,6','pso'),'历史最优单调性已核对','ok'));
assert(has(scan('run_id,'+hdr+'A,1,0,min,2\nB,1,0,min,3\nA,1,1,min,1\nB,1,1,min,2','pso'),'历史最优单调性已核对','ok'));
assert(has(scan('seed,iteration,best_so_far\n1,0,2\n1,1,1','pso'),'缺少分组或方向','gap'));
for(const bad of ['1,1,min,1\n1,2,min,2','2,1,max,7\n2,2,max,5','2,0,max,7\n2,0,max,8','1,1,min,1\n1,2,max,2','0,0,max,1','0,0,max,null','0,0,,0']){
 assert(has(scan(hdr+bad,'ga'),'历史最优单调性需复核','review'));
}
assert(!has(scan('seed,iteration,direction,current_value\n1,1,min,1\n1,2,min,2','pso'),'历史最优'));
assert(!has(scan('seed,iteration,direction,best\n1,1,min,1\n1,2,min,2','ga'),'历史最优'));
assert(!has(scan(hdr+'1,1,min,1\n1,2,min,2','logistic'),'历史最优'));
console.log('Acceptance checks passed for model, data, report, TOPSIS, Markov chains, multi-seed iteration histories and method templates.');
