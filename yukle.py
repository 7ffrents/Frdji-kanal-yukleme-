"""kuyruk/uzun ve kuyruk/kisa klasorlerindeki siradaki videoyu YouTube'a yukler.

Her calismada her klasorden EN ESKI (ada gore ilk) video yuklenir.
Video ile ayni adli bir .json dosyasi varsa baslik/aciklama/etiketler oradan okunur:
{"baslik": "...", "aciklama": "...", "etiketler": ["a", "b"]}

Yuklenen dosyalar yuklendi/ klasorune tasinir.
"""
import json
import os
import shutil
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

KOK = Path(__file__).resolve().parent
KUYRUK = KOK / "kuyruk"
YUKLENDI = KOK / "yuklendi"

# Sadece yerel testte kullanilir: internete cikmaz, yuklemis gibi davranir.
DRY_RUN = os.environ.get("DRY_RUN") == "1"


def erisim_anahtari():
    govde = urllib.parse.urlencode(
        {
            "client_id": os.environ["FRDJI_CLIENT_ID"],
            "client_secret": os.environ["FRDJI_CLIENT_SECRET"],
            "refresh_token": os.environ["FRDJI_REFRESH_TOKEN"],
            "grant_type": "refresh_token",
        }
    ).encode()
    istek = urllib.request.Request("https://oauth2.googleapis.com/token", data=govde)
    with urllib.request.urlopen(istek, timeout=60) as r:
        return json.load(r)["access_token"]


def yukle(video, bilgi, token):
    snippet = {
        "title": str(bilgi.get("baslik", video.stem))[:100],
        "description": str(bilgi.get("aciklama", "")),
        "tags": bilgi.get("etiketler", []),
        "categoryId": str(bilgi.get("kategori", "22")),
    }
    durum = {
        "privacyStatus": bilgi.get("gizlilik", "public"),
        "selfDeclaredMadeForKids": False,
    }
    veri = video.read_bytes()

    baslat = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos"
        "?uploadType=resumable&part=snippet,status",
        data=json.dumps({"snippet": snippet, "status": durum}).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Length": str(len(veri)),
            "X-Upload-Content-Type": "video/mp4",
        },
        method="POST",
    )
    with urllib.request.urlopen(baslat, timeout=60) as r:
        adres = r.headers["Location"]

    gonder = urllib.request.Request(
        adres,
        data=veri,
        headers={"Content-Type": "video/mp4", "Content-Length": str(len(veri))},
        method="PUT",
    )
    with urllib.request.urlopen(gonder, timeout=900) as r:
        return json.load(r)["id"]


def siradaki(tur):
    videolar = sorted((KUYRUK / tur).glob("*.mp4"))
    return videolar[0] if videolar else None


def main():
    token = None
    hata = False

    for tur in ("uzun", "kisa"):
        video = siradaki(tur)
        if video is None:
            print("[%s] kuyruk bos, atlandi." % tur)
            continue

        json_yolu = video.with_suffix(".json")
        bilgi = {}
        if json_yolu.exists():
            bilgi = json.loads(json_yolu.read_text(encoding="utf-8"))

        video_id = None
        for deneme in (1, 2):
            try:
                if DRY_RUN:
                    video_id = "DRYRUN"
                else:
                    if token is None:
                        token = erisim_anahtari()
                    video_id = yukle(video, bilgi, token)
                break
            except urllib.error.HTTPError as e:
                print("[%s] deneme %d HTTP %s: %s" % (tur, deneme, e.code, e.read().decode()[:500]))
                if e.code < 500:
                    break
            except Exception as e:  # ag hatasi vb.
                print("[%s] deneme %d hata: %s" % (tur, deneme, e))

        if video_id is None:
            print("[%s] %s YUKLENEMEDI, kuyrukta birakildi." % (tur, video.name))
            hata = True
            continue

        hedef = YUKLENDI / tur
        hedef.mkdir(parents=True, exist_ok=True)
        shutil.move(str(video), str(hedef / video.name))
        if json_yolu.exists():
            shutil.move(str(json_yolu), str(hedef / json_yolu.name))
        print("[%s] %s yuklendi: %s" % (tur, video.name, video_id))

    sys.exit(1 if hata else 0)


if __name__ == "__main__":
    main()
