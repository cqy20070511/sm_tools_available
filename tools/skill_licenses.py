from skill_fetch import out
import concurrent.futures as cf,requests
sources={'aeon':'aeon-toolkit/aeon/main/LICENSE','networkx':'networkx/networkx/main/LICENSE.txt','statsmodels':'statsmodels/statsmodels/main/LICENSE.txt','scikit-learn':'scikit-learn/scikit-learn/main/COPYING','seaborn':'mwaskom/seaborn/master/LICENSE.md','dask':'dask/dask/main/LICENSE.txt','umap-learn':'lmcinnes/umap/master/LICENSE.txt','sympy':'sympy/sympy/master/LICENSE','polars':'pola-rs/polars/main/LICENSE','matplotlib':'matplotlib/matplotlib/main/LICENSE/LICENSE'}
def fetch(k):
 r=requests.get('https://raw.githubusercontent.com/'+sources[k],timeout=18)
 print(k,r.status_code,r.content[:48])
 if r.ok:(out/(k+'.txt')).write_bytes(r.content)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(6) as ex:list(ex.map(fetch,sources))
