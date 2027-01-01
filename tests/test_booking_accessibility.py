#!/usr/bin/env python3
"""Booking form semantics for accessibility and browser agents."""

from __future__ import annotations

import unittest
from pathlib import Path

from bs4 import BeautifulSoup

from inject_sticky_book_cta import inject

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    ROOT / "appointments" / "code.html",
    ROOT / "appointments" / "woa-booking-forms.html",
)
BOOKING_LINKS = {
    "tattoo": "https://jim.com/a/joshua-hendricks-cole",
    "piercing": "https://jim.com/a/katelyn-delano-rose-morg",
}


class BookingAccessibilityTests(unittest.TestCase):
    def test_direct_booking_buttons_replace_forms(self) -> None:
        for path in FILES:
            soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
            app = soup.select_one("#woa-booking-app")
            self.assertIsNotNone(app, str(path))
            self.assertIsNone(app.find("form"), str(path))
            for service, url in BOOKING_LINKS.items():
                panel = app.select_one(f"#woa-panel-{service}")
                self.assertIsNotNone(panel, str(path))
                self.assertIsNotNone(panel.select_one(f"#woa-form-{service}"), str(path))
                button = panel.select_one(f'a[data-woa-direct-booking="{service}"]')
                self.assertIsNotNone(button, str(path))
                self.assertEqual(button.get("href"), url)
                self.assertEqual(button.get_text(strip=True), {"tattoo": "Book Tattoo Session", "piercing": "Book Piercing with Katie"}[service])
                self.assertTrue(button.get("aria-label"))
            self.assertIsNotNone(app.select_one('a[href="tel:+17252241240"]'))
            self.assertIsNotNone(app.select_one('#woa-panel-tattoo a[href="sms:+17252241240"]'))


class HomepageFloatingPromotionTests(unittest.TestCase):
    def test_homepage_sources_do_not_regenerate_floating_cta(self) -> None:
        sources = (ROOT / "home_work_of_art_tattoo_piercing" / "code.html", ROOT / "code.html")
        for path in sources:
            html = path.read_text(encoding="utf-8")
            with self.subTest(path=path):
                soup = BeautifulSoup(html, "html.parser")
                self.assertIsNone(soup.select_one("a.woa-piercing-float"))
                generated = inject(html, path)
                rendered = BeautifulSoup(generated, "html.parser")
                self.assertIsNone(rendered.select_one("a[data-woa-sticky-book], a.woa-piercing-float"))
                self.assertIsNotNone(rendered.select_one('a[href="/appointments/"]'))
                self.assertEqual(inject(generated, path), generated)

    def test_legacy_promotion_is_removed_and_nonhome_booking_is_preserved(self) -> None:
        html = '<html><head></head><body><a href="/appointments/">Book</a><a class="woa-piercing-float" data-woa-sticky-book="1" href="/appointments/">Old offer</a></body></html>'
        home = inject(html, ROOT / "home_work_of_art_tattoo_piercing" / "code.html")
        self.assertIsNone(BeautifulSoup(home, "html.parser").select_one("a[data-woa-sticky-book]"))
        other = inject(html, ROOT / "appointments" / "code.html")
        self.assertIsNotNone(BeautifulSoup(other, "html.parser").select_one("a[data-woa-sticky-book]"))
        self.assertIsNone(BeautifulSoup(other, "html.parser").select_one("a.woa-piercing-float"))


if __name__ == "__main__":
    raise SystemExit(unittest.main())
