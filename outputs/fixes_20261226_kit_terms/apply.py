# 導入キット4つの利用条件をそろえる（2026-12-26 利用者「うん、キットの利用条件も5製品の名前もそのままで全部進めて」）
import sys,json,os,re
W='/home/kojima/work/'; O=W+'kappstore/outputs/fixes_20261226_kit_terms/'
sys.path.insert(0,W+'kappstore/scripts'); import update_body as u
MID='購入した会社が、自社のお客様の会社に設置して、運用を支援する仕事に使うこともできます。キットそのもの（手順書・スクリプト・ひな形・設定）を、お客様やほかの会社に渡す・売ることはできません。設置のときにお客様のサーバーに置く設定ファイルは、そのお客様の社内で使う分に限って残せます。'
def lic(n): return f'上の条件は、当社が作った手順書・スクリプト・ひな形のものです。{n} 本体と、本体のライセンスが及ぶ部分は AGPL-3.0 に従います。本体を改変してネットワーク越しに使わせるときは、使う人がソースコードを受け取れるようにする必要があります。お客様の会社に設置するときも同じです。'
def rep(s,a,b):
    assert s.count(a)==1,(s.count(a),a[:60]); return s.replace(a,b)
def edit(p,f):
    s=open(W+p,encoding='utf-8').read(); n=f(s); assert n!=s; open(W+p,'w',encoding='utf-8').write(n); print('直した',p)
# 手順書
edit('docuseal-kit/README.md',lambda s:rep(s,'本キットの手順書・訳文・テンプレートは購入者の社内利用に限ります（再配布不可）','本キットの手順書・訳文・テンプレートは購入者の社内利用に限ります（再配布不可）。'+MID+'\n- '+lic('DocuSeal')))
OLD='本キットの文書とスクリプトは、購入者の組織内での利用・改変を許諾します。'
NEW=OLD+'\n再配布・再販売はできません（再配布不可）。\n\n'+MID+'\n\n'
for k,n in (('rustdesk-kit','RustDesk'),('vaultwarden-kit','Vaultwarden')):
    for f in ('README.md','docs/00-README.md'):
        edit(f'{k}/{f}',lambda s:rep(s,re.search(re.escape(OLD)+r'\s*再配布・再販売はご遠慮ください。',s).group(0),NEW+lic(n)))
edit('openvpm-jp-kit/docs/00_はじめに.md',lambda s:s.rstrip('\n')+'\n\n## 利用の条件\n\n本キットの手順書・設定・ひな形は、購入した病院・会社の社内利用に限ります（再配布不可）。\n'+MID+'\n\n'+lic('OpenVPM 日本語版')+'\n')
# 商品の本文（いま公開中のものを直す）
d=u.fetch_ledger(u.env()); json.dump(d,open(O+'before/apps.json','w'),ensure_ascii=False)
B={'f543c9cbd613871b':('docuseal-kit','DocuSeal'),'302ada8100bb954f':('openvpm-jp-kit','OpenVPM 日本語版'),'698fb3cb191d531d':('rustdesk-kit','RustDesk'),'df2772d5a2620760':('vaultwarden-kit','Vaultwarden')}
for i,(k,n) in B.items():
    b=next(a for a in d['apps'] if a['id']==i)['body']
    if k=='openvpm-jp-kit':
        a='- ソースコードは GNU AGPLv3 です。改変したものを院外の人にネット越しで使わせる場合は、改変部分の公開が必要です。'
        nb=rep(b,a,a+'\n- 本キットの手順書・設定・ひな形は、**購入した病院・会社の社内利用に限ります**（再配布不可）。'+MID+'\n- '+lic(n))
    else:
        m=re.search(r'\*\*購入者の社内利用に限ります\*\*（再配布不可）。?',b); assert m,k
        nb=b[:m.start()]+'**購入者の社内利用に限ります**（再配布不可）。'+MID+'\n- '+lic(n)+b[m.end():]
    open(W+f'{k}-sales/body.md','w',encoding='utf-8').write(nb.strip()+'\n'); print('本文',k,len(b),'→',len(nb))
def php(s):
    a="    return $t;\n}\n\n/** FAQ の先頭"
    return rep(s,a,"""    if (strpos($body, '自社のお客様の会社に設置して、運用を支援する仕事に使うこともできます') !== false) {
        $t .= '購入した会社が、自社のお客様の会社に設置して、運用を支援する仕事に使うこともできます。キットそのものを、お客様やほかの会社に渡す・売ることはできません。';
    }
"""+a)
edit('kappstore/public/kapp_kaikiri.php',php)
