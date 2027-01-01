"""Install real client media into the final production realism and portfolio pages."""
from pathlib import Path
import re
GALLERY = "<section id=\"recent-realism-projects\" class=\"py-section-gap px-margin-mobile md:px-margin-desktop bg-surface-container-low border-y border-outline-variant/20\"><div class=\"max-w-5xl mx-auto space-y-8\"><h2 class=\"font-headline-lg text-headline-lg-mobile md:text-headline-lg text-on-surface\">Recent Black &amp; Grey Realism Tattoos</h2><p class=\"font-body-md text-on-surface-variant\">Actual client work by Joshua Cole at Work of Art Tattoo &amp; Piercing in Las Vegas.</p><h3 class=\"font-headline-md text-on-surface text-xl\">Black and grey portrait realism</h3><p class=\"font-body-md text-on-surface-variant\">A custom shoulder portrait with soft tonal transitions, expressive facial features and detailed hair. See the still photo and the short studio video for a second perspective.</p><div style=\"display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:18px;align-items:start;margin:20px 0\"><figure style=\"margin:0\"><img src=\"/realism-tattoos-las-vegas/media/portrait.webp\" alt=\"Black and grey realism tattoo of a smiling woman on an upper arm\" width=\"900\" height=\"1200\" loading=\"lazy\" decoding=\"async\" style=\"width:100%;height:auto;border-radius:8px;display:block\"><figcaption style=\"font-size:.9rem;margin-top:8px\">Portrait tattoo — studio still.</figcaption></figure><figure style=\"margin:0\"><video controls playsinline preload=\"none\" poster=\"/realism-tattoos-las-vegas/media/portrait.webp\" aria-label=\"Portrait tattoo — studio video (silent).\" width=\"432\" height=\"768\" style=\"width:100%;max-height:660px;object-fit:contain;background:#151515;border-radius:8px;display:block\"><source src=\"/realism-tattoos-las-vegas/media/portrait-video.mp4\" type=\"video/mp4\"><a href=\"/realism-tattoos-las-vegas/media/portrait-video.mp4\">Watch video</a></video><figcaption style=\"margin-top:8px;font-size:.9rem\">Portrait tattoo — studio video (silent).</figcaption></figure></div><p class=\"font-body-md text-on-surface-variant\">Studio photographs show the tattoos at the time they were captured; healed results may look different.</p><a class=\"inline-flex bg-secondary text-on-secondary px-8 py-3 font-label-caps text-label-caps uppercase tracking-widest\" href=\"/appointments/\">Book a realism tattoo consultation</a></div></section>"
LINK = '<p class="font-body-md text-on-surface-variant"><a class="text-secondary underline" href="/realism-tattoos-las-vegas/#recent-realism-projects">See Joshua Cole’s recent portrait tattoo, with studio video.</a></p>'
def add_gallery(path):
    if not path.exists():
        raise SystemExit(f'Missing realism page: {path}')
    html = path.read_text(encoding='utf-8')
    if 'id="recent-realism-projects"' in html:
        # Replace previous gallery content so removed artwork cannot survive a rebuild.
        html, count = re.subn(r'<section\b[^>]*\bid="recent-realism-projects"[^>]*>[\s\S]*?</section>', lambda _: GALLERY, html, count=1, flags=re.I)
        if count != 1:
            raise SystemExit(f"Could not locate existing recent realism section in {path}")
        path.write_text(html, encoding="utf-8")
        return
    if 'id="recent-realism-projects"' not in html:
        anchor = re.search(r'<h2\b[^>]*>\s*Realism Tattoo Designs\s*&amp;\s*Ideas\s*</h2>', html, re.I)
        if not anchor:
            raise SystemExit(f'Missing realism gallery anchor: {path}')
        end = html.index('</section>', anchor.end()) + len('</section>')
        path.write_text(html[:end] + '\n' + GALLERY + '\n' + html[end:], encoding='utf-8')
for name in ('index.html', 'code.html'):
    add_gallery(Path('realism-tattoos-las-vegas') / name)
home = Path('index.html')
html = home.read_text(encoding='utf-8')
if '/realism-tattoos-las-vegas/#recent-realism-projects' in html:
    html, count = re.subn(r'<p\b[^>]*>\s*<a\b[^>]*href="/realism-tattoos-las-vegas/#recent-realism-projects"[^>]*>[\s\S]*?</a>\s*</p>', lambda _: LINK, html, count=1, flags=re.I)
    if count != 1:
        raise SystemExit("Could not locate existing recent realism portfolio link")
    home.write_text(html, encoding="utf-8")
else:
    anchor = re.search(r'<section\b[^>]*\bid="portfolio"[^>]*>', html, re.I)
    if not anchor:
        raise SystemExit('Missing homepage portfolio')
    end = html.index('</h2>', anchor.end()) + len('</h2>')
    home.write_text(html[:end] + '\n' + LINK + html[end:], encoding='utf-8')
