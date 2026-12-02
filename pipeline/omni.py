"""Cloned narrator voice with OmniVoice (k2-fsa/OmniVoice, Apache-2.0) on CPU.
Reference voice supplied by the channel owner (voice/NARRATOR_VOICE_ref.wav)."""
import os, re, subprocess
REF = "voice/NARRATOR_VOICE_ref.wav"
REF_TEXT = "नमस्ते दोस्तों, CrikYug में आपका स्वागत है। आज बात करेंगे DRS की, यानी अंपायर के फैसले को चुनौती देने का नियम।"

_U = ("शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस "
      "इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस "
      "इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरेपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ "
      "इकसठ बासठ तिरेसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उनासी अस्सी "
      "इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे").split()
assert len(_U) == 100


def hindi_num(n: int) -> str:
    if n < 100: return _U[n]
    if n < 1000:
        h, r = divmod(n, 100); return f"{_U[h]} सौ" + (f" {_U[r]}" if r else "")
    if n < 100000:
        t, r = divmod(n, 1000); return f"{hindi_num(t)} हज़ार" + (f" {hindi_num(r)}" if r else "")
    return str(n)


# 3 Dec 2026: user complaint "NZ bolwa rahe ho" - team codes are always spoken as full names.
TEAM_SPOKEN = {"IND": "इंडिया", "NZ": "न्यूज़ीलैंड", "AUS": "ऑस्ट्रेलिया", "ENG": "इंग्लैंड", "SA": "साउथ अफ्रीका", "RSA": "साउथ अफ्रीका",
               "SL": "श्रीलंका", "PAK": "पाकिस्तान", "WI": "वेस्टइंडीज़", "BAN": "बांग्लादेश", "AFG": "अफ़ग़ानिस्तान", "ZIM": "ज़िम्बाब्वे",
               "IRE": "आयरलैंड", "NED": "नीदरलैंड्स", "SCO": "स्कॉटलैंड", "UAE": "यूएई", "USA": "अमेरिका", "NEP": "नेपाल", "OMA": "ओमान",
               "PotM": "प्लेयर ऑफ द मैच", "POTM": "प्लेयर ऑफ द मैच", "SR": "स्ट्राइक रेट", "RR": "रन रेट", "LBW": "एल बी डब्ल्यू",
               "न्यूजीलैंड": "न्यूज़ीलैंड"}
_ABBR_RE = re.compile(r"(?<![A-Za-z])(" + "|".join(sorted(map(re.escape, TEAM_SPOKEN), key=len, reverse=True)) + r")(?![A-Za-z])")


def expand_abbr(text: str) -> str:
    text = re.sub(r"(?<![A-Za-z])([A-Z]{2,4})\s*(?:v|vs|VS)\s*([A-Z]{2,4})(?![A-Za-z])",
                  lambda m: f"{TEAM_SPOKEN.get(m[1], m[1])} बनाम {TEAM_SPOKEN.get(m[2], m[2])}" if m[1] in TEAM_SPOKEN and m[2] in TEAM_SPOKEN else m[0], text)
    return _ABBR_RE.sub(lambda m: TEAM_SPOKEN[m[1]], text)


def overs_spoken(text: str) -> str:
    """Only overs: 44.3 ओवर -> 44 ओवर 3 गेंद (digits kept, for engines that read digits). Team codes -> full names."""
    text = expand_abbr(text)
    text = re.sub(r"(\d+)\.([0-5])\s*(?:ओवरों|ओवर|overs|over|ov)", lambda m: f"{m[1]} ओवर" + (f" {m[2]} गेंद" if m[2] != "0" else ""), text)
    return re.sub(r"(ओवर|over)\s+(\d+)\.([1-5])", lambda m: f"{m[2]} ओवर {m[3]} गेंद", text)


def speakable(text: str) -> str:
    text = expand_abbr(text)
    """Digits -> Hindi words so the narrator reads numbers naturally (216/9 -> दो सौ सोलह पर नौ, 41.3 -> इकतालीस पॉइंट तीन)."""
    text = re.sub(r"(\d+)/(\d+)", lambda m: f"{hindi_num(int(m[1]))} पर {hindi_num(int(m[2]))}", text)
    # overs like a commentator: "44.3 ओवर" -> "चवालीस ओवर तीन गेंद", "ओवर 19.4" -> "उन्नीसवें ओवर की चौथी गेंद" style kept simple
    def overs(a, b): return f"{hindi_num(int(a))} ओवर" + (f" {hindi_num(int(b))} गेंद" if int(b) else "")
    text = re.sub(r"(\d+)\.([0-5])\s*(?:ओवरों|ओवर|overs|over|ov)", lambda m: overs(m[1], m[2]), text)
    text = re.sub(r"(ओवर|over)\s+(\d+)\.([1-5])", lambda m: overs(m[2], m[3]), text)
    text = re.sub(r"(\d+)\.(\d+)", lambda m: f"{hindi_num(int(m[1]))} पॉइंट " + " ".join(_U[int(d)] for d in m[2]), text)
    text = re.sub(r"(\d+)%", lambda m: f"{hindi_num(int(m[1]))} प्रतिशत", text)
    return re.sub(r"\d+", lambda m: hindi_num(int(m[0])), text)


_model = None
def _load():
    global _model
    if _model is None:
        import torch
        from omnivoice import OmniVoice
        torch.set_num_threads(os.cpu_count() or 2)
        _model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cpu", dtype=torch.float32)
    return _model


def speak_omni(text: str, path: str):
    """Writes a trimmed, loudness-normalised mp3 and returns caption word timings (spread by spoken length)."""
    import soundfile as sf
    m = _load()
    spoken = speakable(text)
    audio = m.generate(text=spoken, language="hi", ref_audio=REF, ref_text=REF_TEXT, num_step=32, speed=1.08)[0]
    wav = path.replace(".mp3", "_raw.wav"); sf.write(wav, audio, m.sampling_rate)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
                    "silenceremove=stop_periods=-1:stop_threshold=-45dB:stop_duration=0.32:stop_silence=0.28,areverse,"
                    "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,loudnorm=I=-14:TP=-1.5",
                    "-ar", "44100", "-b:a", "192k", path], check=True)
    os.remove(wav)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                               capture_output=True, text=True).stdout.strip())
    # caption words keep the original text (digits stay digits); time share = length of what is actually spoken
    words = text.split()
    weights = [len(speakable(w)) + 2 for w in words]
    tot, t, out = sum(weights), 0.0, []
    for w, k in zip(words, weights):
        d = dur * 0.98 * k / tot
        out.append(dict(t=round(t, 3), d=round(d, 3), w=w)); t += d
    return out
