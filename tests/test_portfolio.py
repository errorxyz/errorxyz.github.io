import unittest
from pathlib import Path


PAGE = Path(__file__).parents[1] / "index.html"
BLOG_TEMPLATE = Path(__file__).parents[1] / "templates" / "blog.html"
POST_TEMPLATE = Path(__file__).parents[1] / "templates" / "post.html"


class PortfolioPageTests(unittest.TestCase):
    def test_home_page_has_resume_led_sections_and_removes_old_chrome(self):
        html = PAGE.read_text(encoding="utf-8")

        for marker in ("#experience", "#work", "#skills", "#contact", "Software Engineer", "Hewlett Packard Enterprise"):
            self.assertIn(marker, html)

        for removed in ("whoami", "hero-badges", "volunteering", "blog-list"):
            self.assertNotIn(removed, html)

    def test_home_page_keeps_accessibility_basics(self):
        html = PAGE.read_text(encoding="utf-8")

        self.assertIn('href="#main-content"', html)
        self.assertIn('<main id="main-content">', html)
        self.assertIn("prefers-reduced-motion", html)
        self.assertIn("focus-visible", html)

    def test_home_page_uses_professional_factual_positioning(self):
        html = PAGE.read_text(encoding="utf-8")

        self.assertIn("Software engineer working across infrastructure, observability, and security.", html)
        self.assertNotIn("I build reliable systems and understand how they break.", html)
        self.assertNotIn("Have a hard systems problem?", html)

    def test_blog_templates_match_main_visual_theme(self):
        for template in (BLOG_TEMPLATE, POST_TEMPLATE):
            html = template.read_text(encoding="utf-8")
            self.assertIn("#fafafa", html)
            self.assertIn("#2563eb", html)
            self.assertIn("Archivo", html)
            self.assertIn("Space Grotesk", html)
            self.assertIn("focus-visible", html)
            self.assertNotIn("JetBrains Mono", html)
            self.assertNotIn("gj@portfolio:~$", html)

    def test_main_navigation_links_to_writing(self):
        html = PAGE.read_text(encoding="utf-8")
        self.assertIn('href="/blog.html"', html)
        self.assertIn('>Writing</a>', html)
