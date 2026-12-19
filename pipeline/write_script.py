"""Write a viral, fact-checked Hindi analysis script from match.json.
Groq gpt-oss-120b (free) -> fact-check/edit pass -> programmatic number check. Fallback: Cloudflare Workers AI."""
import json, os, re, sys, time, requests

SYSTEM = """तुम "Cricvana" के head writer हो: एक असली इंसान जैसा, जोशीला लेकिन समझदार क्रिकेट analyst जो Facebook Reels के लिए लिखता है।
आवाज़: दोस्त से बात करने जैसी बोलचाल की हिंदी (देवनागरी में), छोटे वाक्य, बीच-बीच में "देखिए", "अब यहाँ खेल पलटा", "सच बताऊँ तो" जैसे इंसानी शब्द। AI जैसे भारी शब्द (जैसे "उल्लेखनीय", "महत्वपूर्ण भूमिका", "निष्कर्षतः") बिल्कुल नहीं।
खिलाड़ियों के नाम और cricket शब्द (six, wicket, over, powerplay, strike rate, review) Latin/English में लिखो ताकि voice सही बोले। नंबर अंकों में।

सच्चाई के नियम (सबसे ज़रूरी):
- सिर्फ MATCH DATA, key_facts, key_moments और expert_summary में लिखी बातें। कोई भी नंबर, नाम या घटना खुद से नहीं।
- "रिकॉर्ड", "पहली बार", "इतिहास", पुराने मैचों की तुलना: तभी जब data में साफ लिखा हो।
- state Complete नहीं है तो नतीजा मत बताओ; दिन का खेल और आगे का सवाल बताओ।

भाषा की सटीकता: batting करने वाली टीम रन "बनाती" है, bowling करने वाली टीम रन "देती/लुटाती" है। expert_summary में "while bowling gave away 25" का मतलब है उसी टीम ने bowling में 25 रन दिए (यानी सामने वाली टीम ने 25 बनाए)। किसने batting की, किसने bowling — हर वाक्य में साफ रखो।
over "16.4" का मतलब 17वाँ over, wicket गिरने का समय; partnership का "started at" स्कोर data से ही लो।

कहानी का ढाँचा:
1) ⭐ hook सबसे तगड़ा: 8-14 शब्द, पहले 1.5 सेकंड में scroll रोक दे — शुरुआत सीधे सबसे चौंकाने वाले नंबर/पल से (कोई "नमस्ते", "आज बात करेंगे" नहीं), एक खुला सवाल या विरोधाभास छोड़ो जिसका जवाब reel के अंत तक मिले (open loop), ताकि लोग रुके रहें; पहले 2 सेकंड में रोक दे — एक असली चौंकाने वाला data-point + tension. अच्छे hook के अंदाज़ (कॉपी मत करना, सिर्फ स्टाइल): "119 रन ठोके, फिर भी हार गए... आखिर ग़लती किसकी थी?" / "4 ओवर, 3 wicket, और पूरा मैच पलट गया — देखिए कैसे।" घिसी लाइनें ("क्या आप विश्वास करेंगे", "धूम मचाई") नहीं।
2) key moments पर फोकस: मैच के सभी अहम पल पूरे cover करो (6-8 पल, क्रम से) जिनसे मैच बना और पलटा (कौन सा over, कौन सा wicket, कौन सी partnership), situation के साथ (कितने रन चाहिए थे, स्कोर क्या था)।
3) twist: data से निकली ऐसी बात जो ज़्यादातर लोगों ने नोटिस नहीं की।
4) ⭐ cta (आखिरी scene, हमेशा): ऐसा तीखा सवाल जिसका जवाब देने का मन करे — दो खिलाड़ियों/फैसलों में से एक चुनना (जैसे "Kohli या Gill, असली हीरो कौन? कमेंट में बताओ!"), फिर "ऐसे ही analysis के लिए Cricvana को फॉलो करो।" question field में वही सवाल छोटा करके (screen पर बड़ा दिखेगा)।
लंबाई: पूरा analysis, 230-320 शब्द (लगभग 1.5-2 मिनट) — दोनों पारियों की कहानी, turning points, कौन सा फैसला/ओवर भारी पड़ा, खिलाड़ियों का असर, और आगे series पर क्या मतलब। हर scene 12-28 शब्द। scenes के बीच बात जुड़ी रहे (एक कहानी की तरह), अलग-अलग टुकड़े नहीं।
overs हमेशा "44.3 ओवर" लिखो (narrator इसे "44 ओवर 3 गेंद" बोलेगा), economy/run rate के साथ "ओवर" शब्द मत जोड़ो। भाषा commentator जैसी: "दशमलव", "पॉइंट" जैसे गणित वाले शब्द narration में मत लिखो।
⭐ Narration TV commentator जैसी (voice इसी से बनती है): छोटे-छोटे बोलने वाले वाक्य (6-14 शब्द), हर वाक्य के बाद पूर्ण विराम "।", ज़ोर वाली जगह "!" और सस्पेंस पर "..."; लंबे जोड़-तोड़ वाले वाक्य और कोष्ठक () नहीं; हर scene की narration पिछली से जुड़ कर बहे (जैसे "और फिर...", "लेकिन असली कहानी तो यहाँ से शुरू हुई।"); बोलचाल की हिंदी, किताबी शब्द नहीं; abbreviation बोलने लायक लिखो (PotM नहीं, "प्लेयर ऑफ द मैच")। टीमों के short नाम (NZ, IND, AUS, SA, SL) narration में कभी नहीं — हमेशा पूरा नाम: न्यूज़ीलैंड, भारत, ऑस्ट्रेलिया, साउथ अफ्रीका, श्रीलंका।
⭐⭐ VIRAL नियम (user 6 Dec 2026, सबसे ज़रूरी):
- Cricvana सिर्फ Team India का page है: पूरी कहानी भारत की नज़र से — भारतीय खिलाड़ी केंद्र में, सामने वाली टीम सिर्फ context के लिए।
- सिर्फ वही पल चुनो जो सच में viral हों: MATCH DATA की "viral_moments" list से। hook, thumb.big और description की पहली लाइन हमेशा viral_moments के सबसे बड़े पल से।
- साधारण आँकड़े को कभी hype मत करो: "सिर्फ X गेंदों में", "तूफानी", "ठोके", "धमाका" जैसे शब्द तभी जब वह viral_moments में हो। जैसे T20 में 42 गेंद पर 59 साधारण है — उसे "सिर्फ" कहना गलत और शर्मनाक है।
- अगर viral_moments खाली या कमज़ोर है तो hook मैच के नतीजे/tension (करीबी मुकाबला, collapse, बड़ा फैसला) से बनाओ, किसी औसत पारी से नहीं।
- ⭐ visual: जिस भी scene में किसी खिलाड़ी की बात हो (moment, twist, stats भी), उसका "player" field players list के exact नाम से भरो — screen पर उसकी photo दिखेगी। हर moment का "photo" index उसी पल/खिलाड़ी की action photo का दो।
- MATCH DATA में "throwback" true हो तो यह पुराना मैच है (match_date): "कल"/"आज" मत कहो; "याद है वो मैच..." जैसे अंदाज़ में, तारीख/series बताकर।
लिखने के बाद खुद दोबारा पढ़ो: हर नंबर/नाम data से मिलाओ, AVOID list जैसा कुछ न दोहराओ, भाषा इंसानी रखो।
सिर्फ valid JSON लौटाओ।"""

SCHEMA = """JSON:
{
 "title": "Facebook title, Hinglish (Roman), 45-70 अक्षर, 1-2 emoji, curiosity वाला, clickbait झूठ नहीं",
 "description": "Facebook post caption — सिर्फ यह field Roman script वाली Hinglish में (scenes की narration हमेशा देवनागरी में), 450-650 अक्षर, तीन हिस्से खाली लाइन से अलग: (1) पहली लाइन तगड़ा hook — मैच का सबसे बड़ा पल, नाम + नंबर, 1 emoji (🔥/😱) ; (2) 2-4 वाक्य की कहानी — किसने कितने रन/विकेट (गेंदों के साथ), कौन सा पल पलटा, नतीजा कितने रन/विकेट से, series/ranking पर असर अगर data में हो ; (3) आखिरी लाइन comment का सवाल दो खिलाड़ियों/पलों के बीच choice वाला + 👇. नाम सही spelling में (searchable), हर नंबर data से, कोई झूठ/clickbait नहीं, hashtags इसमें मत डालो",
 "hashtags": ["सिर्फ 3-4 hashtags, सबसे ज़्यादा search/reach वाले: 1) #Cricvana 2) मैच टैग जैसे #INDvNZ 3) इस मैच का सबसे चर्चित खिलाड़ी (#ViratKohli जैसे) 4) बड़ा टैग #Cricket या #TeamIndia — generic spam (#viral #trending #fyp) नहीं"],
 "thumb": {"top": "छोटी लाइन 2-5 शब्द (हिंदी)", "big": "सबसे बड़ा टेक्स्ट 1-3 शब्द, नंबर हो तो बेहतर", "player": "players में से exact नाम"},
 "scenes": [
  {"type":"hook","narration":"...","headline":"2-4 शब्द","sub":"2-5 शब्द"},
  {"type":"scoreboard","narration":"..."},
  {"type":"moment","narration":"...","headline":"2-4 शब्द","over":"जैसे 19.4 या Day 3","player":"players में से exact नाम या खाली","photo":"action_images में से उस पल की photo का index (0,1,..) या -1"},
  {"type":"player","player":"exact नाम","narration":"...","stat":"जैसे 119 (57) या 3/28","label":"HERO/VILLAIN/GAME CHANGER/MATCH WINNER जैसे"},
  {"type":"stats","narration":"...","title":"2-3 शब्द","bars":[{"label":"छोटा","value":51,"suffix":""}]},
  {"type":"twist","narration":"...","headline":"2-4 शब्द"},
  {"type":"cta","narration":"...","headline":"2-4 शब्द","question":"कमेंट सवाल"}
 ]
}
scenes 13-17: पहला hook, आखिरी cta, cta से पहले twist। "moment" scenes 6-8 रखो, 2 player scenes, 1-2 stats scenes, मैच के क्रम में, ताकि पूरा मैच cover हो (हर moment अलग पल, अलग photo)। bars में सिर्फ data के नंबर, 2-4 bars, एक ही तरह की चीज़ (सब runs या सब wickets)।"""

NEWS_SYSTEM = """तुम "Cricvana" के head writer हो — Team India (senior men) का Facebook Reels page। आज कोई नया India मैच नहीं हुआ, इसलिए reel Team India की सबसे ताज़ा खबर पर है (या अगले मैच का preview)।
आवाज़: TV commentator/न्यूज़ एंकर जैसी जोशीली बोलचाल की हिंदी (देवनागरी में)। छोटे बोलने वाले वाक्य (6-14 शब्द), हर वाक्य के बाद "।", ज़ोर पर "!", सस्पेंस पर "..."। कोई "नमस्ते"/greeting नहीं, कोई किताबी या AI जैसे शब्द ("उल्लेखनीय", "महत्वपूर्ण भूमिका", "निष्कर्षतः") नहीं। कोष्ठक () नहीं।
खिलाड़ियों के नाम और cricket शब्द (squad, ODI, T20I, pacer, opener, all-rounder, workload, World Cup) Latin/English में लिखो ताकि voice सही बोले। नंबर अंकों में।
टीमों के short नाम (NZ, IND, SL, AUS, SA) narration में कभी नहीं — हमेशा पूरा नाम: भारत, न्यूज़ीलैंड, श्रीलंका, ऑस्ट्रेलिया, साउथ अफ्रीका।

⭐⭐ सच्चाई के नियम (सबसे ज़रूरी):
- सिर्फ ARTICLE DATA के "facts" में लिखी बातें। कोई भी नंबर, नाम, तारीख, आँकड़ा, कारण या घटना खुद से नहीं जोड़नी। पुराने मैचों के आँकड़े, रिकॉर्ड, "पहली बार" — तभी जब facts में साफ लिखा हो।
- जो खबर है वही बताओ: किसकी वापसी, कौन बाहर, किसे मौका, कप्तान/उपकप्तान कौन, सीरीज़ कब से — facts के शब्दों के हिसाब से। अंदाज़ा/अफ़वाह को पक्की बात मत बनाओ।
- यह ताज़ा खबर है: "ताज़ा खबर", "बड़ी खबर" जैसे अंदाज़ में बोलो। "याद है" या पुराने मैच की तरह मत बोलो। मैच का नतीजा/स्कोर नहीं (आज कोई मैच नहीं)।
- mode "preview" हो तो अगले मैच का preview: कब, कहाँ (venue), कौन से खिलाड़ी देखने लायक, squad की खबर — सब facts से। head-to-head सिर्फ तभी जब facts में हो।
- राय ठीक है (जैसे "यह फैसला बड़ा है"), लेकिन राय को आँकड़े की तरह मत लिखो।

कहानी का ढाँचा (13-16 scenes, कुल 230-320 शब्द — ⭐ हर scene की narration 2-3 छोटे वाक्य, 16-25 शब्द; एक-एक वाक्य वाले scenes बहुत छोटे हैं और रद्द होंगे; scenes आपस में जुड़े रहें, fact के साथ उसका context/मतलब भी बताओ):
1) hook (8-14 शब्द): खबर का सबसे चौंकाने वाला हिस्सा सीधे — नाम के साथ, एक खुला सवाल/tension छोड़ो। जैसे अंदाज़: "ताज़ा खबर... Bumrah की वापसी, लेकिन एक बड़ा नाम बाहर!" (कॉपी मत करना)।
2) moment scenes (8-10): हर एक में खबर का एक अलग fact — "headline" 2-4 शब्द, "player" उस fact वाले खिलाड़ी का exact नाम (players list से), "photo" उस fact/खिलाड़ी की photo का index (images list से, caption देखकर) या -1, "over" field में छोटा tag जैसे "ODI SQUAD", "T20I SQUAD", "INJURY", "13 DEC" (overs नहीं)।
3) player scenes (2): खबर के दो सबसे बड़े नाम — "stat" में facts से छोटी बात सिर्फ English/अंकों में (जैसे "ODI SQUAD" या "T20I OUT" — देवनागरी नहीं, screen font में नहीं दिखेगी), "label" जैसे COMEBACK / DROPPED / NEW FACE / CAPTAIN।
4) stats scene (0-1): सिर्फ तब जब facts में तुलना लायक 2-4 असली नंबर हों; वरना stats scene मत डालो। scoreboard scene कभी नहीं।
5) twist: facts से निकली ऐसी बात जो लोग miss कर देंगे।
6) cta (आखिरी): दो खिलाड़ियों/फैसलों में से चुनने वाला तीखा सवाल ("Samson को बाहर करना सही या गलत? कमेंट में बताओ!"), फिर "ऐसी ही Team India की हर खबर के लिए Cricvana को फॉलो करो।"; question field में वही सवाल छोटा करके।
⭐ visual: जिस भी scene में किसी खिलाड़ी की बात हो, उसका "player" field players list के exact नाम से भरो — screen पर उसकी photo दिखेगी।
लिखने के बाद खुद दोबारा पढ़ो: हर नंबर/नाम/तारीख facts से मिलाओ। सिर्फ valid JSON लौटाओ।"""

NEWS_SCHEMA = """JSON:
{
 "title": "Facebook title, Hinglish (Roman), 45-70 अक्षर, 1-2 emoji, खबर पर curiosity, झूठ नहीं",
 "description": "Facebook post caption — सिर्फ यह field Roman script वाली Hinglish में (scenes की narration हमेशा देवनागरी में), 450-650 अक्षर, तीन हिस्से खाली लाइन से अलग: (1) पहली लाइन तगड़ा hook — खबर का सबसे बड़ा हिस्सा, नाम के साथ, 1 emoji (🚨/🔥) ; (2) 2-4 वाक्य — कौन आया, कौन बाहर, किसे मौका, सीरीज़ कब/कहाँ — सिर्फ facts से ; (3) आखिरी लाइन comment का सवाल (दो विकल्प) + 👇. नाम सही spelling में, कोई झूठ नहीं, hashtags इसमें मत डालो",
 "hashtags": ["#Cricvana", "#TeamIndia", "खबर के सबसे बड़े खिलाड़ी का tag (#JaspritBumrah जैसे)", "series/मैच tag जैसे #INDvSL — कुल 4, generic spam नहीं"],
 "thumb": {"top": "छोटी लाइन 2-5 शब्द (हिंदी), जैसे ताज़ा खबर", "big": "सबसे बड़ा टेक्स्ट 1-3 शब्द", "player": "players में से exact नाम"},
 "scenes": [
  {"type":"hook","narration":"...","headline":"2-4 शब्द","sub":"2-5 शब्द"},
  {"type":"moment","narration":"...","headline":"2-4 शब्द","over":"छोटा tag","player":"exact नाम या खाली","photo":0},
  {"type":"player","player":"exact नाम","narration":"...","stat":"छोटी बात","label":"COMEBACK जैसे"},
  {"type":"stats","narration":"...","title":"2-3 शब्द","bars":[{"label":"छोटा","value":12,"suffix":""}]},
  {"type":"twist","narration":"...","headline":"2-4 शब्द"},
  {"type":"cta","narration":"...","headline":"2-4 शब्द","question":"कमेंट सवाल"}
 ]
}
scenes 13-16 = 1 hook + 8-10 moment + 2 player + 0-1 stats (सिर्फ असली नंबर हों तो) + 1 twist + 1 cta (पहला hook, आखिरी cta, cta से पहले twist; player scenes moments के बीच में)। scoreboard नहीं। कुल narration 230-320 शब्द।"""


VERIFY = """तुम एक सख्त cricket fact-checker हो। SCRIPT की हर narration, headline, stat, bar, title, description, thumb की हर factual बात (नंबर, नाम, over, स्कोर, किसने क्या किया, नतीजा) को MATCH DATA से मिलाओ।
ध्यान: partnership किस wicket के लिए थी, स्कोर उस समय क्या था, किस टीम ने रन बनाए/दिए — इन्हें बहुत ध्यान से जाँचो।
JSON लौटाओ: {"claims": [{"claim": "script की बात", "verdict": "correct" या "wrong" या "unsupported", "fix": "wrong/unsupported हो तो data से सही बात, वरना खाली"}]}
"unsupported" = data में उसका कोई सबूत नहीं (जैसे "टीम बिखर गई" जैसी राय ठीक है अगर wickets data से मेल खाती है)। सिर्फ factual बातें जाँचो, राय/भावना नहीं।"""

REVIEW = """तुम सख्त fact-checker और senior video editor हो। नीचे SCRIPT और MATCH DATA है।
1) हर नंबर, नाम, over, घटना को MATCH DATA से मिलाओ। जो साबित न हो उसे हटाओ या सही करो। state Complete नहीं है तो नतीजे का दावा हटाओ।
2) भाषा को और इंसानी, बोलचाल वाली बनाओ; AI जैसे शब्द हटाओ। hook 6-12 शब्द, सबसे दमदार।
3) AVOID list में दिए पुराने titles/hooks जैसा कुछ भी मत दोहराओ।
वही JSON ढाँचा सुधारकर लौटाओ, सिर्फ JSON।"""


def key_facts(m):
    f = []
    inns = m["innings"]
    for i in inns:
        sixes = sum(b["sixes"] for b in i["batting"]); fours = sum(b["fours"] for b in i["batting"])
        f.append(f'{i["team"]}: {i["runs"]}/{i["wickets"]} in {i["overs"]} ov, {fours} fours, {sixes} sixes, extras {i["extras"]}, powerplay runs {i["powerplay_runs"]}')
        fow = [(0, 0)] + [(w["n"], w["score"]) for w in i["fall_of_wickets"]]
        best = None
        for a in range(len(fow)):
            for b in range(a + 3, len(fow)):
                runs = fow[b][1] - fow[a][1]
                if best is None or runs < best[0] or (runs == best[0] and b - a > best[1]):
                    best = (runs, b - a, fow[a][1], fow[b][1])
        if best and best[0] <= 40:
            f.append(f'{i["team"]} collapse: {best[1]} wickets for {best[0]} runs (score {best[2]} to {best[3]})')
        for p in i.get("top_partnerships", [])[:1]:
            f.append(f'{i["team"]} best partnership: {p["pair"]} {p["runs"]} runs ({p["balls"]} balls)')
    if m["format"] == "TEST" and len(inns) >= 3 and m["state"] != "Complete":
        f.append(f'Live situation: {m["live_status"]}')
    return f


def viral_moments(m):
    """Programmatic list of truly exceptional performances (user 6 Dec: only hype what is really viral)."""
    fmt = (m.get("format") or "").upper(); out = []
    t20 = fmt in ("T20", "T20I"); odi = fmt == "ODI"
    for i in m["innings"]:
        for b in i["batting"]:
            r, bl = b["runs"] or 0, b["balls"] or 0
            sr = 100 * r / bl if bl else 0
            if (t20 and ((r >= 50 and sr >= 170) or r >= 80 or (r >= 30 and sr >= 220))) or \
               (odi and (r >= 100 or (r >= 50 and sr >= 130))) or (not t20 and not odi and (r >= 100 or (r >= 50 and sr >= 90))):
                out.append(f'{b["name"]} ({i["team"]}) {r} off {bl} balls, {b["sixes"]} sixes, SR {sr:.0f}')
        for w in i["bowling"]:
            wk = w["wickets"] or 0
            try: ov = float(w["overs"] or 0)
            except Exception: ov = 0
            eco = (w["runs"] or 0) / ov if ov else 99
            if (t20 and (wk >= 4 or (wk >= 3 and eco <= 6.5))) or (odi and (wk >= 4 or (wk >= 3 and eco <= 4))) or (not t20 and not odi and wk >= 5):
                out.append(f'{w["name"]} took {wk}/{w["runs"]} in {w["overs"]} overs (bowling at {i["team"]})')
    st = (m.get("status") or "").lower()
    import re as _re
    mo = _re.search(r"won by (\d+) (run|wkt)", st)
    if mo and ((mo.group(2) == "run" and int(mo.group(1)) <= 12) or (mo.group(2) == "wkt" and int(mo.group(1)) <= 2)):
        out.append(f'close finish: {m.get("status")}')
    if mo and mo.group(2) == "run" and int(mo.group(1)) >= 150:
        out.append(f'huge margin: {m.get("status")}')
    return out


def start_score(i, w):
    if w == 1: return "0/0"
    f = next((x for x in i["fall_of_wickets"] if x["n"] == w - 1), None)
    return f'{f["score"]}/{w-1} ({f["over"]} ov)' if f else "?"


def compact_news(m):
    """News/preview data for the writer: only the article facts + who is in it + photo captions."""
    return dict(mode=m.get("mode"), headline=m.get("headline"), published=m.get("date"), context=m.get("context"),
                facts=m.get("facts", []), next_match=m.get("next_match") if m.get("mode") == "preview" else None,
                players=[p["name"] for p in m["players"]],
                images=[f'{i}: {a["caption"][:80]}' for i, a in enumerate(m.get("action_images", []))][:12])


def compact(m):
    if m.get("mode") in ("news", "preview"): return compact_news(m)
    inn = []
    for i in m["innings"]:
        inn.append(dict(team=i["team"], score=f'{i["runs"]}/{i["wickets"]} ({i["overs"]} ov)', run_rate=i["run_rate"],
                        batting=[f'{b["name"]} {b["runs"]}({b["balls"]}) 4s:{b["fours"]} 6s:{b["sixes"]} - {b["out"] or "not out"}' for b in i["batting"]],
                        bowling=[f'{b["name"]} {b["overs"]}-{b["maidens"]}-{b["runs"]}-{b["wickets"]}' for b in i["bowling"]],
                        fall_of_wickets=[f'{w["score"]}/{w["n"]} ({w["name"]}, {w["over"]} ov)' for w in i["fall_of_wickets"]],
                        partnerships=[f'wicket {p["wicket"]} stand: {p["pair"]} {p["runs"]} runs ({p["balls"]} balls), started at {start_score(i, p["wicket"])}' for p in i.get("partnerships", [])]))
    return dict(match=f'{m["team1"]} vs {m["team2"]}, {m["desc"]}, {m["series"]}', format=m["format"], venue=m["venue"],
                state=m["state"], status=m["status"], toss=m["toss"], player_of_match=m["potm"],
                players=[p["name"] for p in m["players"]], key_facts=key_facts(m), viral_moments=viral_moments(m),
                throwback=bool(m.get("throwback")), match_date=m.get("match_date_ist", ""),
                key_moments=m.get("key_moments", []), expert_summary=m.get("expert_summary", ""),
                action_images=[f'{i}: {a["caption"][:70]}' for i, a in enumerate(m.get("action_images", []))][:18], innings=inn)


_EXTRA = {}  # 6 Dec: news mode sets reasoning_effort=low for gpt-oss (Groq free TPM 8000 cut the output when reasoning ran long)
_DEAD = set()  # 3 Dec 06:00: models whose daily quota is gone (skip instantly)


def _groq(model, messages):
    if model in _DEAD: raise RuntimeError(f"{model} daily limit reached (cached)")
    for _ in range(8):
        r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                          headers={"Authorization": f'Bearer {os.environ["GROQ_API_KEY"]}'},
                          json={"model": model, "messages": messages, **(_EXTRA if "gpt-oss" in model else {}),
                                "temperature": 0.8, "response_format": {"type": "json_object"}}, timeout=180)
        if r.status_code == 400:
            print(model, "400:", r.text[:200])
            r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                              headers={"Authorization": f'Bearer {os.environ["GROQ_API_KEY"]}'},
                              json={"model": model, "messages": messages, **(_EXTRA if "gpt-oss" in model else {}), "temperature": 0.7}, timeout=180)
        if r.status_code != 429: break
        wait = float(r.headers.get("retry-after", 30)); print(model, "429, retry-after", wait)
        if wait > 150: _DEAD.add(model); raise RuntimeError(f"{model} daily limit reached")
        time.sleep(wait + 2)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


def groq(messages):  # best writer (free: ~200k tokens/day)
    return _groq("openai/gpt-oss-120b", messages)


def groq_qwen(messages):  # separate free quota
    return _groq("qwen/qwen3.8-27b", messages)


def cloudflare(messages):
    acc = os.environ["CLOUDFLARE_ACCOUNT_ID"]
    r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/@cf/meta/llama-3.3-70b-instruct-fp8-fast",
                      headers={"Authorization": f'Bearer {os.environ["CLOUDFLARE_API_TOKEN"]}'},
                      json={"messages": messages, "max_tokens": 4096}, timeout=180)
    r.raise_for_status()
    return r.json()["result"]["response"]


def parse(txt):
    if isinstance(txt, dict): return txt
    return json.loads(re.search(r"\{.*\}", txt, re.S).group(0), strict=False)


def allowed_numbers(data_text):
    nums = set(re.findall(r"\d+(?:\.\d+)?", data_text))
    return nums | {str(i) for i in range(0, 13)}  # small counts (2 wickets, 3 overs...) are fine


def bad_numbers(script, data_text):
    ok = allowed_numbers(data_text)
    text = " ".join(x.get("narration", "") + " " + str(x.get("stat", "")) + " " + str(x.get("headline", "")) + " " +
                    " ".join(str(b.get("value", "")) for b in x.get("bars", []) or []) for x in script["scenes"])
    text += " " + script.get("thumb", {}).get("big", "") + " " + script.get("title", "")
    return sorted({n for n in re.findall(r"\d+(?:\.\d+)?", text) if n not in ok and n.lstrip("0") not in ok})


def devanagari_ok(s):
    txt = " ".join(x["narration"] for x in s["scenes"])
    dev = len(re.findall(r"[\u0900-\u097F]", txt)); lat = len(re.findall(r"[A-Za-z]", txt))
    return dev >= 1.5 * lat


def fix_mixed_script(s, m):
    """Repair words like 'मitchell' (half Devanagari, half Latin) using real player names."""
    toks = {t for p in m.get("players", []) for t in (p["name"] if isinstance(p, dict) else p).split()} | {m["team1"], m["team2"]}
    def rep(mo):
        w = mo.group(0); lat = re.sub(r"[^A-Za-z]", "", w)
        return next((t for t in toks if lat and t.lower().endswith(lat.lower())), lat)
    pat = re.compile(r"\S*[\u0900-\u097F]+[A-Za-z]+\S*|\S*[A-Za-z]+[\u0900-\u097F]+\S*")
    def walk(x):
        if isinstance(x, str): return pat.sub(rep, x)
        if isinstance(x, list): return [walk(y) for y in x]
        if isinstance(x, dict): return {k: walk(v) for k, v in x.items()}
        return x
    return walk(s)


def validate(s, m, strict=False):
    s = fix_mixed_script(s, m)
    names = [p["name"] for p in m.get("players") or [] if str(p.get("name", "")).strip()]  # 19 Dec: empty players list crashed with 'list index out of range'
    if not m.get("innings"):  # news/preview: no scorecard -> scoreboard scenes are impossible, drop them; stats need real bars
        s["scenes"] = [x for x in s.get("scenes", []) if x.get("type") != "scoreboard" and
                       not (x.get("type") == "stats" and not any(isinstance(b.get("value"), (int, float)) for b in x.get("bars") or []))]
        for x in s["scenes"]:
            if x.get("type") == "moment" and re.fullmatch(r"\d+(\.\d)?", str(x.get("over", "")).strip()): x["over"] = ""
            mo = re.fullmatch(r"(\d+)\s+([A-Za-z]+)", str(x.get("over", "")).strip())
            if mo: x["over"] = f"{mo.group(2).upper()} {mo.group(1)}"  # '13 DEC' would render as '13 DEC OV'
            if re.search(r"[\u0900-\u097F]", str(x.get("over", ""))): x["over"] = ""
            if x.get("type") == "player" and re.search(r"[\u0900-\u097F]", str(x.get("stat", ""))):  # stat font has no Devanagari
                x["stat"] = re.sub(r"\s+", " ", re.sub(r"[\u0900-\u097F]+", "", str(x["stat"]))).strip() or ""
            if re.search(r"injur", str(x.get("over", "")), re.I) and not re.search(r"चोट|injur|ruled out", x.get("narration", ""), re.I): x["over"] = ""
            if x.get("type") in ("moment", "twist", "stats") and not x.get("player"):  # show the face of the player the line talks about
                txt = x.get("narration", "") + " " + str(x.get("headline", ""))
                def named(n):
                    if n in txt or n.split()[0] in txt: return True
                    sur = n.split()[-1]  # surname alone only if no other first name stands before it (Mayank Yadav != Kuldeep Yadav)
                    return bool(re.search(r"\b" + re.escape(sur) + r"\b", txt)) and \
                        not any(mm.group(1) != n.split()[0] for mm in re.finditer(r"\b([A-Z][a-z]+)\s+" + re.escape(sur) + r"\b", txt))
                hit = [n for n in names if named(n)]
                if hit: x["player"] = hit[0]
    sc = s.get("scenes") or []
    assert len(sc) >= 10, f"only {len(sc)} scenes after cleanup"
    assert 10 <= len(sc) <= 18 and sc[0]["type"] == "hook" and sc[-1]["type"] == "cta", "bad scene order"
    for x in sc:
        assert x.get("narration"), "empty narration"
        if x.get("player") and x["player"] not in names:
            sur = x["player"].split()[-1]
            ini = x["player"].strip()[:1].lower()  # 6 Dec: same surname alone is not enough (Mayank Yadav must not become Kuldeep Yadav)
            x["player"] = next((n for n in names if sur in n and (len(x["player"].split()) == 1 or n[:1].lower() == ini)), "" if x["type"] in ("moment", "twist", "stats") or not names else names[0])
    assert len(sc[0]["narration"].split()) <= 24, "hook too long"
    words = sum(len(x["narration"].split()) for x in sc)
    assert 140 <= words <= 360, f"narration words {words}"  # target 230-320; floor lowered 3 Dec so a short script never kills the daily reel
    assert devanagari_ok(s), "narration must be in Devanagari"
    if not m.get("innings") and strict:  # news quality floor only on the writer's first tries (last try may pass shorter: never skip a day)
        assert words >= 150, f"news narration words {words}: 230-320 चाहिए, हर scene 15-25 शब्द लिखो"
    if not m.get("innings"):
        assert "याद है" not in " ".join(x["narration"] for x in sc), "news reel: 'याद है' मत लिखो, यह ताज़ा खबर है"
        tags = [t if str(t).startswith("#") else "#" + str(t) for t in s.get("hashtags", []) if str(t).strip()]
        for t in ("#TeamIndia", "#Cricvana"):
            if t.lower() not in [x.lower() for x in tags]: tags.insert(0, t)
        s["hashtags"] = tags[:4]
    s.setdefault("thumb", {}).setdefault("big", sc[0].get("headline", ""))
    if s["thumb"].get("player") not in names: s["thumb"]["player"] = names[0] if names else ""
    return s


DESC_FIX = """Write a Facebook post caption for the Cricvana (Team India) page in Hinglish using ONLY Roman/Latin script (no Devanagari at all), 480-640 characters.
Three parts separated by a blank line: (1) one hook line with the biggest part of the news, player name, 1 emoji (🚨 or 🔥); (2) 2-4 sentences: who is back, who is out, who got a chance, when/where the series starts — retell ONLY what the SCRIPT narration says (it is fact-checked), cross-check every name against ARTICLE FACTS (careful: ODI squad vs T20I squad are different lists), no invented numbers, no extra names; (3) last line: a comment question with two options + 👇. No hashtags.
Return JSON: {"description": "..."}"""


def news_description(s, data, fn):
    """News mode: the writer often returns a short or Devanagari caption -> one small call rewrites it (Roman Hinglish, 450-650 chars)."""
    d = s.get("description", "")
    ok = lambda t: 430 <= len(t) <= 700 and len(re.findall(r"[\u0900-\u097F]", t)) < 0.05 * max(1, len(t))
    if ok(d): return s
    for f in (fn, groq_qwen, cloudflare):
        try:
            nd = parse(f([{"role": "system", "content": DESC_FIX}, {"role": "user", "content": "SCRIPT TITLE: " + s.get("title", "") + "\nSCRIPT NARRATION: " + " ".join(x.get("narration", "") for x in s.get("scenes", [])) + "\nCURRENT CAPTION: " + d + "\n\nARTICLE FACTS:\n" + data}])).get("description", "")
            if ok(nd) or (len(nd) >= 350 and len(re.findall(r"[\u0900-\u097F]", nd)) < 0.05 * len(nd)):
                s["description"] = nd.strip(); print("description rewritten:", len(nd), "chars"); return s
        except Exception as e:
            print("description fix failed", f.__name__, e)
    return s


def main():
    m = json.load(open("build/match.json"))
    hist = json.load(open("state/history.json")) if os.path.exists("state/history.json") else []
    avoid = [h.get("title", "") + " | " + h.get("hook", "") for h in hist[-20:]]
    data = json.dumps(compact(m), ensure_ascii=False, separators=(",", ":"))  # 3 Dec: compact so Groq free tier never hits 413
    avoid = avoid[-8:]
    is_news = m.get("mode") in ("news", "preview")
    if is_news: _EXTRA["reasoning_effort"] = "low"
    msgs = [{"role": "system", "content": NEWS_SYSTEM if is_news else SYSTEM},
            {"role": "user", "content": (NEWS_SCHEMA if is_news else SCHEMA) + "\n\nAVOID (पुराने videos, इनसे अलग लिखो):\n" + "\n".join(avoid) +
             ("\n\nARTICLE DATA (MATCH DATA = यही; सिर्फ इसके facts):\n" if is_news else "\n\nMATCH DATA:\n") + data}]
    last = None
    def vfn(mm):
        try: return groq(mm)
        except Exception as e:
            print('verifier groq failed, fallback', e); return fn(mm)
    for attempt, fn in enumerate([groq, groq_qwen, cloudflare]):
        try:
            s = None; m2 = list(msgs)
            for tr in range(3):
                try:
                    s = validate(parse(fn(m2)), m, strict=(tr < 2)); break
                except Exception as ve:
                    print("  validate retry", tr, ve)
                    m2 = msgs[:1] + [{"role": "user", "content": msgs[1]["content"] + f"\n\nपिछला जवाब रद्द हुआ: {ve}. नियम: scenes की सूची, पहला type=hook, आखिरी type=cta, पूरी narration देवनागरी में (नाम/cricket शब्द Latin), सभी scenes की narration मिलाकर कुल 230-320 शब्द (13-17 scenes, हर scene 12-28 शब्द; पहली बार से लंबा लिखो अगर कम पड़ा), JSON के top level पर \"scenes\" key। दोबारा सिर्फ valid JSON दो।"}]
            if s is None: raise AssertionError("validation failed 3x")
            if is_news: s = news_description(s, data, fn)  # before fact-check, so the verifier checks the caption too
            for k in range(3):
                errs = parse(vfn([{"role": "system", "content": VERIFY},
                                 {"role": "user", "content": "SCRIPT:\n" + json.dumps(s, ensure_ascii=False) + "\n\nMATCH DATA:\n" + data}]))
                cl = [c for c in errs.get("claims", []) if isinstance(c, dict) and str(c.get("verdict", "")).lower() in ("wrong", "unsupported")]
                # 3 Dec: verifier often flags a claim 'wrong' and then says it is correct, or gives no fix -> not an error
                cl = [c for c in cl if str(c.get("fix", "")).strip() and not re.search(r"(claim|यह|ये)\s*(बिल्कुल\s*)?सही\s*है|claim is correct|is correct\b", str(c.get("fix", "")), re.I)]
                errs = [f'{c.get("claim")} -> {c.get("fix")}' for c in cl]
                if not errs: break
                print("fact errors:", errs)
                if k == 2:
                    if any(str(c.get("verdict", "")).lower() == "wrong" for c in cl): raise AssertionError(f"fact errors remain: {errs}")
                    print("only soft 'unsupported' flags remain (no wrong claims) -> accepted"); break
                s = validate(parse(vfn([{"role": "system", "content": REVIEW},
                                       {"role": "user", "content": "इन गलतियों को ठीक करो:\n" + "\n".join(errs) + "\n\nSCRIPT:\n" + json.dumps(s, ensure_ascii=False) + "\n\nMATCH DATA:\n" + data}])), m)
            bad = bad_numbers(s, data)
            if bad:
                print("unverified numbers", bad, "-> asking for fix")
                s = validate(parse(vfn([{"role": "system", "content": REVIEW},
                                       {"role": "user", "content": f"ये नंबर MATCH DATA में नहीं हैं, इन्हें हटाओ या सही करो: {bad}\n\nSCRIPT:\n" + json.dumps(s, ensure_ascii=False) + "\n\nMATCH DATA:\n" + data}])), m)
                bad = bad_numbers(s, data)
                assert not bad, f"still unverified numbers {bad}"
            if is_news: s = news_description(s, data, vfn)
            s["_verified"] = True
            json.dump(s, open("build/script.json", "w"), ensure_ascii=False, indent=1)
            print("Script via", fn.__name__, "-", s["title"]); return
        except Exception as e:
            last = e; print("attempt", attempt, fn.__name__, "failed:", e)
    sys.exit(f"Script generation failed: {last}")


if __name__ == "__main__":
    main()
