import re
import requests

def weather_answer(question, lang):
    if not re.search(r'погод|температур|weather|forecast|ауа\s*рай|күн рай',question,re.I):
        return None
    labels={'ru':('Укажите город, например: погода в Астане.','Погода сейчас','Температура','Ветер','Не удалось получить погоду. Попробуйте позже.'),'kk':('Қаланы көрсетіңіз, мысалы: Астанадағы ауа райы.','Қазіргі ауа райы','Температура','Жел','Ауа райын алу мүмкін болмады.'),'en':('Specify a city, e.g. weather in Astana.','Current weather','Temperature','Wind','Weather unavailable. Try again later.')}
    ask,title,temp,wind,error=labels.get(lang,labels['ru'])
    aliases={'Astana':r'астан|astana|нур.?султан','Almaty':r'алмат|almaty','Karaganda':r'караган|қараған|karaganda','Shymkent':r'шымкент|shymkent','London':r'лондон|london','Moscow':r'москв|moscow','New York':r'нью.?йорк|new york'}
    city=next((k for k,v in aliases.items() if re.search(v,question,re.I)),None)
    if not city:
        m=re.search(r'(?:\bв\s+|\bin\s+|\bfor\s+)([\w -]+)',question,re.I)
        if m: city=m.group(1).strip()
    if not city:return ask
    try:
        r=requests.get('https://geocoding-api.open-meteo.com/v1/search',params={'name':city,'count':1,'language':lang},timeout=8);r.raise_for_status();p=r.json()['results'][0]
        r=requests.get('https://api.open-meteo.com/v1/forecast',params={'latitude':p['latitude'],'longitude':p['longitude'],'current':'temperature_2m,apparent_temperature,wind_speed_10m','daily':'temperature_2m_max,temperature_2m_min','timezone':'auto','forecast_days':2},timeout=8);r.raise_for_status();d=r.json();c=d['current']
        result=f"{title} — {p['name']} ({c['time'].replace('T',' ')}):\n{temp}: {c['temperature_2m']} °C\n{wind}: {c['wind_speed_10m']} km/h"
        if re.search(r'завтра|tomorrow|ертең|forecast|прогноз',question,re.I):
            a=d['daily'];result+=f"\n{a['time'][1]}: {a['temperature_2m_min'][1]}…{a['temperature_2m_max'][1]} °C"
        return result+'\nOpen-Meteo'
    except (requests.RequestException,KeyError,IndexError,ValueError):return error
