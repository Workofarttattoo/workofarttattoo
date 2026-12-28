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
FORM_IDS = ("woa-form-tattoo",)


class BookingAccessibilityTests(unittest.TestCase):
    def test_visible_controls_have_explicit_labels_and_unique_ids(self) -> None:
        for path in FILES:
            soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
            ids: list[str] = []
            for form_id in FORM_IDS:
                form = soup.find("form", id=form_id)
                self.assertIsNotNone(form, f"{path}: missing {form_id}")
                for control in form.find_all(["input", "select", "textarea"]):
                    if control.name == "input" and control.get("type", "").lower() == "hidden":
                        continue
                    if control.get("name") == "_woa_hp":
                        continue
                    control_id = control.get("id")
                    self.assertTrue(control_id, f"{path}: {form_id} {control.get('name')} missing id")
                    label = form.find("label", attrs={"for": control_id})
                    self.assertIsNotNone(
                        label,
                        f"{path}: {form_id} {control.get('name')} missing explicit label[for]",
                    )
                    ids.append(control_id)
            self.assertEqual(len(ids), len(set(ids)), f"{path}: duplicate form control ids")

    def test_booking_destinations_are_unchanged(self) -> None:
        for path in FILES:
            text = path.read_text(encoding="utf-8")
            self.assertEqual(
                text.count('action="https://formsubmit.co/thewhiteknight702@gmail.com"'),
                1,
                f"{path}: tattoo booking destination changed",
            )


    def test_piercing_uses_direct_booking_only(self) -> None:
        for path in FILES:
            soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
            panel = soup.select_one('#woa-panel-piercing')
            self.assertIsNotNone(panel, str(path))
            self.assertIsNone(panel.find('form'), str(path))
            self.assertIsNotNone(panel.select_one('#woa-form-piercing'), str(path))
            button = panel.select_one('a[data-woa-piercing-booking-start]')
            self.assertIsNotNone(button, str(path))
            self.assertEqual(button.get('href'), 'https://jim.com/a/katelyn-delano-rose-morg')
            self.assertEqual(button.get_text(strip=True), 'Book Now')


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
