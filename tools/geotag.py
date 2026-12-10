"""Download the demo day photos and embed simulated GPS + capture time (EXIF).

Run: python -I tools/geotag.py   (from the ireland-demo-photos folder)
"""
import io
import os
import urllib.request
from PIL import Image
from PIL.TiffImagePlugin import IFDRational

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "photos")

# file name, Flickr URL, lat, lng, local time (Ireland, UTC+0 in December)
PHOTOS = [
    ("2026-12-08_01_trinity-front-square.jpg", "https://live.staticflickr.com/4105/5062107117_a80fcf518c_b.jpg", 53.34385, -6.25735, "2026:12:08 11:15:22"),
    ("2026-12-08_02_dublin-castle.jpg", "https://live.staticflickr.com/4444/37534680904_7ce8b91979_b.jpg", 53.34285, -6.26700, "2026:12:08 13:47:05"),
    ("2026-12-08_03_hapenny-bridge.jpg", "https://live.staticflickr.com/2368/2925474702_6d28727aef_b.jpg", 53.34660, -6.26150, "2026:12:08 15:52:41"),
    ("2026-12-08_04_temple-bar.jpg", "https://live.staticflickr.com/1536/25486653424_b665c5fa2e_b.jpg", 53.34550, -6.26420, "2026:12:08 16:38:17"),
    ("2026-12-09_01_gravity-bar.jpg", "https://live.staticflickr.com/198/507116000_7d6a06c0fb_b.jpg", 53.34190, -6.28670, "2026:12:09 10:56:30"),
    ("2026-12-09_02_kilmainham-gaol.jpg", "https://live.staticflickr.com/65535/50849026071_fcc8785997_b.jpg", 53.34195, -6.30965, "2026:12:09 12:51:12"),
    ("2026-12-09_03_st-patricks.jpg", "https://live.staticflickr.com/4443/38065024722_5404032d40_b.jpg", 53.33975, -6.27125, "2026:12:09 15:09:48"),
    ("2026-12-09_04_brazen-head.jpg", "https://live.staticflickr.com/8263/8619733117_9f73037576_b.jpg", 53.34490, -6.27625, "2026:12:09 19:04:26"),
    ("2026-12-10_01_glendalough-upper-lake-v3.jpg", "https://live.staticflickr.com/3923/14851156971_7f1b25f32b_b.jpg", 53.00650, -6.35000, "2026:12:10 10:48:55"),
    ("2026-12-10_02_glendalough-round-tower.jpg", "https://live.staticflickr.com/65535/12033809753_9aeb9394e3_b.jpg", 53.01045, -6.32760, "2026:12:10 12:06:03"),
    ("2026-12-10_03_kilkenny-castle-v3.jpg", "https://live.staticflickr.com/1883/44092454854_74f3a73551_b.jpg", 52.65000, -7.24900, "2026:12:10 15:01:39"),
    ("2026-12-10_04_kytelers-inn.jpg", "https://live.staticflickr.com/65535/52886754890_be353ac4ac_b.jpg", 52.65345, -7.25330, "2026:12:10 19:12:44"),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Referer": "https://www.flickr.com/",
    "Accept": "image/avif,image/webp,image/*,*/*;q=0.8",
}


def dms(value):
    # Work in integer units of 1/10000 arc-second so rounding can never produce
    # 60 seconds or 60 minutes (e.g. 6.35 -> 6°20'60"), which readers reject.
    total = round(abs(value) * 3600 * 10000)
    d, rem = divmod(total, 3600 * 10000)
    m, s = divmod(rem, 60 * 10000)
    return (IFDRational(d, 1), IFDRational(m, 1), IFDRational(s, 10000))


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, url, lat, lng, when in PHOTOS:
        data = urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=30).read()
        im = Image.open(io.BytesIO(data)).convert("RGB")
        exif = Image.Exif()
        exif[0x010F] = "Apple"            # Make
        exif[0x0110] = "iPhone 14"        # Model
        exif[0x0132] = when               # DateTime
        exif_ifd = exif.get_ifd(0x8769)
        exif_ifd[0x9003] = when           # DateTimeOriginal
        exif_ifd[0x9004] = when           # DateTimeDigitized
        exif_ifd[0x9011] = "+00:00"       # OffsetTimeOriginal
        gps = exif.get_ifd(0x8825)
        gps[0] = b"\x02\x03\x00\x00"      # GPSVersionID
        gps[1] = "N" if lat >= 0 else "S"
        gps[2] = dms(lat)
        gps[3] = "E" if lng >= 0 else "W"
        gps[4] = dms(lng)
        path = os.path.join(OUT, name)
        im.save(path, "JPEG", quality=92, exif=exif.tobytes())
        print(f"{name}: {im.width}x{im.height}  {lat:.5f},{lng:.5f}  {when}")


if __name__ == "__main__":
    main()
