import requests, time
BASE="https://data-api.binance.vision"
try:TREND={x["item"]["symbol"].upper()+"USDT" for x in requests.get("https://api.coingecko.com/api/v3/search/trending",timeout=10).json()["coins"]}
except:TREND=set()
def ema(f,p):
 k=2/(p+1);e=f[0]
 for x in f[1:]:e=x*k+e*(1-k)
 return e
def rsi(f,p=14):
 g=l=0
 for i in range(-p,0):
  d=f[i]-f[i-1]
  if d>0:g+=d
  else:l-=d
 return 100 if l==0 else 100-100/(1+(g/p)/(l/p))
def puanla(s):
 try:
  d=requests.get(f"{BASE}/api/v3/klines",params={"symbol":s,"interval":"5m","limit":210},timeout=15).json()
  f=[float(x[4]) for x in d];h=[float(x[5]) for x in d]
 except:return None
 if len(f)<200 or max(f[-48:])/min(f[-48:])<1.015:return None
 fiyat=f[-1];e20,e50,e200=ema(f,20),ema(f,50),ema(f,200);r=rsi(f)
 oran=h[-1]/(sum(h[-21:-1])/20);direnc=max(f[-51:-1]);puan=0;sebep=[]
 if fiyat>e20>e50:puan+=15;sebep.append("Trend yukari")
 if fiyat>e200:puan+=10;sebep.append("EMA200 ustu")
 if oran>=2:puan+=25;sebep.append(f"Hacim x{oran:.1f}")
 elif oran>=1.5:puan+=15;sebep.append(f"Hacim x{oran:.1f}")
 elif oran>=1.2:puan+=8
 if 50<=r<=70:puan+=20;sebep.append(f"RSI {r:.0f}")
 elif 45<=r<50:puan+=10
 if fiyat>direnc:puan+=20;sebep.append("Direnc kirildi")
 elif fiyat>direnc*0.99:puan+=10;sebep.append("Dirence yakin")
 if f[-1]>f[-5]:puan+=10
 if r>78:puan-=15;sebep.append("Sismis")
 if ema(f,12)>ema(f,26):puan+=10;sebep.append("MACD yukari")
 if f[-1]>f[-13]:puan+=10;sebep.append("Momentum")
 if f[-1]/f[-9]>1.08:puan-=20;sebep.append("Asiri pump")
 if f[-1]<e20:puan-=10
 hiz=(f[-1]/f[-13]-1)*100;puan+=15 if hiz>=3 else 10 if hiz>=2 else 5 if hiz>=1 else 0;sebep.append(f"Hiz %{hiz:.1f}") if hiz>=1 else None
 if True:
   try:
    fr=float(requests.get("https://www.okx.com/api/v5/public/funding-rate",params={"instId":s[:-4]+"-USDT-SWAP"},timeout=5).json()["data"][0]["fundingRate"])
    oi=requests.get("https://www.okx.com/api/v5/rubik/stat/contracts/open-interest-history",params={"instId":s[:-4]+"-USDT-SWAP","period":"1H","limit":5},timeout=5).json()["data"]
    oi_artis=float(oi[0][1])/float(oi[-1][1]) if len(oi)>1 else 1
    if fr<0 and oi_artis>1.01 and oran>=1.3:puan+=25;sebep.append(f"SIKISMA funding {fr*100:.3f} OI x{oi_artis:.2f}")
    elif fr<0:puan+=5;sebep.append(f"Funding ters {fr*100:.3f} OI x{oi_artis:.2f}")
   except Exception as e:sebep.append(f"HATA {str(e)[:40]}")
   return s,puan,round(r),fiyat,sebep
r=requests.get(f"{BASE}/api/v3/ticker/24hr",timeout=15).json()
liste=[x for x in r if x["symbol"].endswith("USDT") and not any(a in x["symbol"] for a in ["UP","DOWN","USDC","FDUSD","UUSDT","EURUSDT","RLUSDUSDT","TUSDUSDT","DAIUSDT","USD1USDT","BFUSDUSDT","XUSDUSDT"])]
liste.sort(key=lambda x:float(x["quoteVolume"]),reverse=True)
sonuc=[]
for x in liste[:80]:
 s=puanla(x["symbol"])
 if s:sonuc.append(s)
 time.sleep(0.05)
sonuc.sort(key=lambda x:x[1],reverse=True);his=int(requests.get("https://api.alternative.me/fng/",timeout=10).json()["data"][0]["value"]);print("HIS:",his);sonuc=[(s,p+(10 if his>=55 else -10 if his<=35 else 0),r,f,b) for s,p,r,f,b in sonuc];sonuc.sort(key=lambda x:x[1],reverse=True)
try:
 import xml.etree.ElementTree as ET
 basliklar=[]
 for u in ["https://www.coindesk.com/arc/outboundfeeds/rss/","https://cointelegraph.com/rss","https://decrypt.co/feed","https://bitcoinmagazine.com/feed","https://cryptoslate.com/feed/","https://u.today/rss"]:
  kok=ET.fromstring(requests.get(u,timeout=10).content)
  basliklar+=[i.findtext("title","").lower() for i in kok.iter("item")][:5]
 iyi=sum(any(k in b for k in ["etf","listing","partnership","launch","approval","record"]) for b in basliklar)
 kotu=sum(any(k in b for k in ["hack","lawsuit","ban","crash","exploit","fraud"]) for b in basliklar)
 haber=max(-10,min(10,(iyi-kotu)*2))
except:haber=0
print("HABER:",haber);sonuc=[(s,p+haber+(15 if s in TREND else 0),r,f,b) for s,p,r,f,b in sonuc];sonuc.sort(key=lambda x:x[1],reverse=True)
print("EN IYI 10 COIN:")
for s,puan,r,fiyat,sebep in sonuc[:10]:
 print(f"{s}: {puan}/100 RSI:{r} Fiyat:{fiyat} {', '.join(sebep)}")
if sonuc and sonuc[0][1]>=85:print("SINYAL:",sonuc[0][0],sonuc[0][1],"puan - TEST ALIM")
else:print("85 ustu yok, alim yok")
import json,os
kasa=json.load(open("kasa.json")) if os.path.exists("kasa.json") else {"usdt":100.0,"pozisyon":None}
fiyatlar={s[0]:s[3] for s in sonuc};esik=65+(5 if len(kasa.get("defter",[]))>=3 and sum(x["kar"] for x in kasa["defter"][-3:])<0 else 0);btc=float(requests.get("https://data-api.binance.vision/api/v3/ticker/24hr?symbol=BTCUSDT",timeout=10).json()["priceChangePercent"]);print("BTC 24S:",btc);esik+=15 if btc<-3 else 0;esik+=10 if sonuc and sum(x["kar"] for x in kasa.get("defter",[]) if x["sembol"]==sonuc[0][0])<0 else 0;esik+=10 if sum(x["kar"] for x in kasa.get("defter",[]) if x.get("saat")==__import__("datetime").datetime.now().hour)<0 else 0;print("ESIK:",esik)
esik=min(esik,70)
pozisyonlar=kasa.get("pozisyonlar") or ([kasa["pozisyon"]] if kasa.get("pozisyon") else [])
durum=[]
for p in list(pozisyonlar):
 f=fiyatlar.get(p["sembol"])
 if not f:
  try:f=float(requests.get("https://data-api.binance.vision/api/v3/ticker/price",params={"symbol":p["sembol"]},timeout=10).json()["price"])
  except:f=p["alis"]
 p["son"]=f;d=(f-p["alis"])/p["alis"]
 if d<=-0.01 or d>=0.01 or time.time()-p.get("zaman",0)>7200 or p["sembol"] not in [x[0] for x in sonuc]:
  kasa["usdt"]+=p["tutar"]*(1+d);pozisyonlar.remove(p);durum.append(f"SATTI {p['sembol']} %{d*100:+.2f}")
  kasa.setdefault("defter",[]).append({"sembol":p["sembol"],"puan":p.get("puan",0),"kar":round(d*100,2),"saat":__import__("datetime").datetime.now().hour})
  kasa["defter"][-1]["zaman"]=time.time()
 else:durum.append(f"{p['sembol']} %{d*100:+.2f} = {p['tutar']*(1+d):.2f} USDT")
for s,puan,r,fiyat,se in sonuc:
 if len(pozisyonlar)>=4 or puan<esik or kasa["usdt"]<10:break
 if s in [p["sembol"] for p in pozisyonlar]:continue
 if any(x.get("sembol")==s and time.time()-x.get("zaman",0)<3600 for x in kasa.get("defter",[])):continue
 tutar=min(25.0,kasa["usdt"]);kasa["usdt"]-=tutar;pozisyonlar.append({"sembol":s,"alis":fiyat,"son":fiyat,"tutar":tutar,"puan":puan,"zaman":__import__("time").time()});durum.append(f"YENI ALDI {s} {tutar:.2f} USDT Puan:{puan}")
kasa["pozisyonlar"]=pozisyonlar;kasa["pozisyon"]=pozisyonlar[0] if pozisyonlar else None
toplam=kasa["usdt"]+sum(p["tutar"]*p.get("son",p["alis"])/p["alis"] for p in pozisyonlar)
print("KASA:",round(toplam,2),"Nakit:",round(kasa["usdt"],2),durum)
json.dump(kasa,open("kasa.json","w"))
t=os.environ.get("TELEGRAM_TOKEN");c=os.environ.get("TELEGRAM_CHAT")
mesaj=f"Bitcoin Beyni\nEn iyi: {sonuc[0][0]} {sonuc[0][1]} puan\nKasa: {toplam:.2f} USDT ({toplam-100:+.2f})\nNakit: {kasa['usdt']:.2f} USDT\n"+"\n".join(durum or ["Pozisyon yok"])
if durum or __import__("datetime").datetime.now().minute%15<2:requests.post(f"https://api.telegram.org/bot{t}/sendMessage",data={"chat_id":c,"text":mesaj})
