"""Keep the Dec. 30 owner-approved retirement and booking routes in build output."""
from pathlib import Path
import re
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
SMS = "sms:+17252241240"
FLASH = "flash_art_deals_under_100"
REDIRECT = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
            '<meta name="robots" content="noindex,follow">'
            '<meta http-equiv="refresh" content="0;url=/appointments/">'
            '<title>Appointments | Work of Art Tattoo</title></head><body>'
            '<p>This promotion has ended. <a href="/appointments/">View current booking options</a>.</p>'
            '</body></html>\n')

def edit(path, fn):
    original = path.read_text(encoding="utf-8")
    updated = fn(original)
    if updated != original:
        path.write_text(updated, encoding="utf-8")

def remove_flash_links(raw):
    anchor = r'<a\b[^>]*\bhref=["\'](?:https://www\.workofarttattoo\.com)?/' + FLASH + r'/?["\'][^>]*>[\s\S]*?</a>'
    raw = re.sub(r'<li\b[^>]*>\s*' + anchor + r'\s*</li>', '', raw, flags=re.I)
    return re.sub(anchor, '', raw, flags=re.I)

def route_anchor(raw, label, href, new_label=None):
    # Match the visible CTA only, preserving its classes and other attributes.
    pattern = r'(<a\b[^>]*\bhref=)(["\'])([^"\']*)\2([^>]*>)(\s*)' + re.escape(label) + r'(\s*</a>)'
    def update(m):
        return m[1]+m[2]+href+m[2]+m[4]+m[5]+(new_label or label)+m[6]
    return re.sub(pattern, update, raw, flags=re.I)

def appointments(raw):
    raw = re.sub(r'(<a\b[^>]*data-woa-direct-booking="tattoo"[^>]*>)\s*Book Now\s*</a>',r'\1Book Tattoo Session</a>',raw)
    raw = re.sub(r'(<a\b[^>]*data-woa-direct-booking="piercing"[^>]*>)\s*Book Now\s*</a>',r'\1Book Piercing with Katie</a>',raw)
    return raw.replace('For a consultation or to book with Teralyn, <a href="tel:+17252241240" style="color:#ffe088;text-decoration:underline">call the studio</a>.',
        'Not ready to book a paid session? <a href="sms:+17252241240" style="color:#ffe088;text-decoration:underline">Request a free tattoo consultation</a>. No deposit is needed for a consultation. To book with Teralyn, <a href="tel:+17252241240" style="color:#ffe088;text-decoration:underline">call the studio</a>.')

def walkin(raw):
    for before, after in [("CHECK TODAY'S SLOTS","TEXT FOR TODAY'S AVAILABILITY"),("GET INSTANT QUOTE","REQUEST A FREE QUOTE"),("Check walk-in availability",None),("TEXT FOR TODAY'S AVAILABILITY",None),("REQUEST A FREE QUOTE",None)]:
        raw = route_anchor(raw,before,SMS,after)
    # Floating availability button contains a decorative nested span.
    raw = re.sub(r'(<a\b[^>]*\bhref=)(["\'])/appointments/\2([^>]*>\s*<span class="relative flex h-3 w-3">[\s\S]*?</span>\s*CHECK WALK-IN AVAILABILITY\s*</a>)',lambda m:m[1]+m[2]+SMS+m[2]+m[3],raw,flags=re.I)
    return raw

def coverup(raw):
    for before,after in [("Send Joshua a Photo",None),("Book cover-up consult","Request a free cover-up consult"),("SCHEDULE ONLINE","TEXT FOR A FREE CONSULT"),("Request a free cover-up consult",None),("TEXT FOR A FREE CONSULT",None)]:
        raw=route_anchor(raw,before,SMS,after)
    return raw

def apply():
    for name in ("code.html","index.html"):
        (ROOT/FLASH/name).write_text(REDIRECT,encoding="utf-8")
    for path in ROOT.rglob("*.html"):
        if any(p in path.relative_to(ROOT).parts for p in (".git",".github",".snapshots","skipped_upload_build",FLASH,"artists_raw")):
            continue
        edit(path,remove_flash_links)
    for slug, transform in (("appointments",appointments),("walk-in-tattoos-las-vegas",walkin),("cover-up-tattoos-las-vegas",coverup)):
        for name in ("code.html","index.html"):
            p=ROOT/slug/name
            if p.is_file(): edit(p,transform)
    print("Preserved owner-approved retired offer and consultation routes.")

def verify():
    for name in ("code.html","index.html"):
        raw=(ROOT/FLASH/name).read_text()
        assert 'noindex,follow' in raw and 'url=/appointments/' in raw and 'under $100' not in raw.lower()
    for name in ("sitemap.xml","sitemap-static-pages.xml"):
        assert FLASH not in (ROOT/name).read_text(), f"Retired flash URL in {name}"
    assert (ROOT/"sitemap.xml").read_bytes()==(ROOT/"sitemap-static-pages.xml").read_bytes()
    for name in ("code.html","index.html"):
        for slug in ("appointments","walk-in-tattoos-las-vegas","cover-up-tattoos-las-vegas"):
            p=ROOT/slug/name
            if not p.is_file(): continue
            soup=BeautifulSoup(p.read_text(),"html.parser")
            def links(label):
                return [a.get("href") for a in soup.find_all("a") if " ".join(a.stripped_strings).lower()==label.lower()]
            if slug=="appointments":
                assert links("Book Tattoo Session")==["https://jim.com/a/joshua-hendricks-cole"]
                assert links("Book Piercing with Katie")==["https://jim.com/a/katelyn-delano-rose-morg"]
                assert links("Request a free tattoo consultation")==[SMS]
                assert not soup.select_one("#woa-booking-app form")
            elif slug=="walk-in-tattoos-las-vegas":
                assert links("TEXT FOR TODAY'S AVAILABILITY")==[SMS]
                assert links("REQUEST A FREE QUOTE")==[SMS]
            else:
                assert links("Send Joshua a Photo")==[SMS,SMS]
                assert links("TEXT FOR A FREE CONSULT")==[SMS]
    for path in (ROOT/"index.html",ROOT/"realism-tattoos-las-vegas"/"index.html",ROOT/"realism-tattoos-las-vegas"/"code.html"):
        raw=path.read_text().lower()
        assert "underwater-hammerhead.webp" not in raw and "underwater-rays.webp" not in raw and "underwater leg" not in raw, f"Retired portfolio content in {path}"
    realism=(ROOT/"realism-tattoos-las-vegas"/"index.html").read_text()
    assert "portrait.webp" in realism and "portrait-video.mp4" in realism
    assert "dustin-project-gallery" in (ROOT/"second-chance-ink"/"index.html").read_text()
    print("Verified retired offer, portrait and consultation routes.")

if __name__=="__main__":
    import sys
    if "--verify" in sys.argv: verify()
    else: apply()
