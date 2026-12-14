# -*- coding: utf-8 -*-
"""
Unit tests for VietnamGuide Content-as-Code Depth & Quality Auditor.
Validates frontmatter parsing, structural elements counting, empirical signal extraction,
and ensures canonical Markdown files meet strict editorial depth standards.
"""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

# Add ops directory to sys.path
OPS_DIR = Path(__file__).resolve().parent.parent
if str(OPS_DIR) not in sys.path:
    sys.path.insert(0, str(OPS_DIR))

import content_depth_auditor as auditor


class TestContentDepthAuditor(unittest.TestCase):
    """Test suite for content depth auditor parser, metrics, and contracts."""

    def test_parse_frontmatter_valid(self):
        sample = (
            "---\n"
            'title: "Sample Travel Guide"\n'
            'slug: "sample-guide"\n'
            'route_path: "destinations/sample-guide"\n'
            'travel_cluster: "hanoi-red-river-delta"\n'
            'last_verified: "2026-10-20"\n'
            'author: "Editorial Team"\n'
            "reading_time_minutes: 8\n"
            "word_count: 1400\n"
            "verified: true\n"
            "---\n"
            "# Main Heading\n\n"
            "This is body text."
        )
        fm, body = auditor.parse_frontmatter(sample)
        self.assertEqual(fm.get("title"), "Sample Travel Guide")
        self.assertEqual(fm.get("slug"), "sample-guide")
        self.assertEqual(fm.get("reading_time_minutes"), 8)
        self.assertEqual(fm.get("word_count"), 1400)
        self.assertTrue(fm.get("verified"))
        self.assertIn("This is body text.", body)

    def test_parse_frontmatter_missing(self):
        sample = "# Plain Markdown\nNo frontmatter here."
        fm, body = auditor.parse_frontmatter(sample)
        self.assertEqual(fm, {})
        self.assertEqual(body, sample)

    def test_count_substantive_words(self):
        sample = (
            "# Main Title\n\n"
            "<!-- This is a comment that should not be counted -->\n"
            "Here is the first sentence with substantive prose.\n\n"
            "```python\n"
            "def code_block():\n"
            "    return 'should not be counted'\n"
            "```\n\n"
            "> [!NOTE]\n"
            "> This is a blockquote advice.\n\n"
            "| Header 1 | Header 2 |\n"
            "| :--- | :--- |\n"
            "| Cell 1 | Cell 2 |\n\n"
            "A second paragraph with [a markdown link](https://vietnamguide.net) that stays."
        )
        word_count = auditor.count_substantive_words(sample)
        # Should count words from the 2 prose paragraphs only
        self.assertGreater(word_count, 10)
        self.assertLess(word_count, 35)

    def test_extract_empirical_signals(self):
        sample = (
            "The VIP limousine charges 280,000 VND per ticket ($11.00 USD). "
            "The journey covers 160 km along expressway CT04 in 3.5 hours at speeds up to 100 km/h."
        )
        signals = auditor.extract_empirical_signals(sample)
        self.assertGreaterEqual(signals["currency_mentions"], 2)  # 280,000 VND and $11.00 USD
        self.assertGreaterEqual(signals["distance_mentions"], 2)  # 160 km and 100 km/h
        self.assertGreaterEqual(signals["transit_time_mentions"], 1)  # 3.5 hours
        self.assertGreaterEqual(signals["total_empirical_signals"], 5)

    def test_count_markdown_elements(self):
        sample = (
            "## Overview\nSection text.\n\n"
            "## Logistics and Transport\nSection text.\n\n"
            "### Morning Departure\nDetails.\n\n"
            "| Option | Price |\n"
            "| :--- | :--- |\n"
            "| Bus | 250,000 VND |\n\n"
            "> [!NOTE]\n"
            "> Always carry small banknotes.\n\n"
            "## Frequently Asked Questions\nFAQ text."
        )
        elems = auditor.count_markdown_elements(sample)
        self.assertEqual(elems["h2_count"], 3)
        self.assertEqual(elems["h3_count"], 1)
        self.assertEqual(elems["table_count"], 1)
        self.assertEqual(elems["blockquote_count"], 2)
        self.assertEqual(elems["callout_count"], 1)
        self.assertTrue(elems["has_faq"])

    def test_canonical_content_files_pass_depth_audit(self):
        content_root = OPS_DIR.parent / "content"
        self.assertTrue(content_root.exists(), "content/ root directory must exist")

        md_files = list(content_root.rglob("*.md"))
        self.assertGreater(
            len(md_files), 0, "There must be at least one canonical article in content/"
        )

        faq_guides = 0
        for md_path in md_files:
            report = auditor.audit_markdown_file(md_path, min_words=1350, min_hls=95.0)
            self.assertTrue(
                report["passed"],
                f"Content depth audit failed for {md_path.name}: {report.get('errors')}",
            )
            self.assertGreaterEqual(
                report["word_count"],
                1350,
                f"{md_path.name} must have >= 1350 substantive words",
            )
            self.assertEqual(
                report["slop_report"]["tier1_count"],
                0,
                f"{md_path.name} must have 0 Tier 1 clichés",
            )
            self.assertEqual(
                report["slop_report"]["tier13_count"],
                0,
                f"{md_path.name} must have 0 Tier 13 slop/meta-jargon/cliché hits",
            )
            self.assertLessEqual(
                report.get("em_dash_count", 0),
                2,
                f"{md_path.name} must have <= 2 em-dashes (Stage 230)",
            )
            self.assertEqual(
                report["slop_report"]["hls_score"],
                100.0,
                f"{md_path.name} HLS must be 100.0/100",
            )
            self.assertGreaterEqual(
                report["empirical_signals"]["total_empirical_signals"],
                80,
                f"{md_path.name} must contain >= 80 empirical signals",
            )
            if report["elements"]["has_faq"]:
                faq_guides += 1
                self.assertGreaterEqual(
                    report["elements"]["faq_qa_count"],
                    2,
                    f"{md_path.name} must include >= 2 extractable Q&A items under its FAQ H2",
                )
            self.assertGreaterEqual(
                report["internal_links"],
                3,
                f"{md_path.name} must include >= 3 unique canonical internal links",
            )
        self.assertGreaterEqual(faq_guides, 200, "Core corpus must retain >= 200 high-value authored FAQ guides")

    def test_canonical_content_registry_parity_and_no_duplicates(self):
        import json

        content_root = OPS_DIR.parent / "content"
        registry_path = OPS_DIR / "route_registry.json"
        self.assertTrue(registry_path.exists(), "ops/route_registry.json must exist")

        reg_data = json.loads(registry_path.read_text(encoding="utf-8"))
        registry_routes = {
            str(r.get("path", "")).strip("/")
            for r in reg_data.get("routes", [])
            if r.get("path")
        }

        dir_report = auditor.audit_content_directory(content_root, min_words=1350, min_hls=95.0)
        self.assertTrue(
            dir_report["passed"],
            f"Directory audit failed: failed_files={dir_report['failed_files']}, duplicates={dir_report.get('duplicate_route_paths')}",
        )
        self.assertGreaterEqual(dir_report["scanned_files"], 282)
        self.assertEqual(dir_report["scanned_files"], len(registry_routes))
        self.assertEqual(dir_report["passed_files"], dir_report["scanned_files"])
        self.assertEqual(dir_report.get("duplicate_route_paths"), [])
        self.assertEqual(dir_report.get("orphan_routes"), [])

        seen_routes = set()
        for r in dir_report["results"]:
            fm = r.get("frontmatter", {})
            rp = str(fm.get("route_path", "")).strip()
            self.assertEqual(
                set(fm.keys()),
                set(auditor.MANDATORY_FRONTMATTER_FIELDS),
                f"Frontmatter keys must be strictly the 9 canonical keys for '{rp}'",
            )
            self.assertIn(
                fm.get("travel_cluster"),
                auditor.CANONICAL_TRAVEL_CLUSTERS,
                f"travel_cluster must be in 12 canonical clusters for '{rp}'",
            )
            self.assertEqual(
                fm.get("word_count"),
                r.get("word_count"),
                f"Frontmatter word_count must match substantive word count for '{rp}'",
            )
            self.assertIn(rp, registry_routes, f"route_path '{rp}' must exist in route_registry.json")
            self.assertNotIn(rp, seen_routes, f"Duplicate route_path '{rp}' found")
            seen_routes.add(rp)
        self.assertEqual(len(seen_routes), dir_report["scanned_files"])

    def test_compile_guide_content_and_php_runtime_bridge(self):
        import compile_guide_content as compiler

        content_root = OPS_DIR.parent / "content"
        md_files = sorted(content_root.rglob("*.md"))
        self.assertGreaterEqual(len(md_files), 282)

        for md_path in md_files:
            compiled = compiler.compile_markdown_file(md_path)
            self.assertTrue(
                compiled["passed"],
                f"Compilation failed for {md_path.name}: {compiled['errors']}",
            )
            self.assertIn("vg-guide-hero", compiled["hero_html"])
            self.assertIn("<h1>", compiled["hero_html"])
            self.assertNotIn("<h1", compiled["body_html"].lower())
            self.assertGreaterEqual(compiled["stats"]["h2_count"], 4)
            self.assertGreaterEqual(compiled["stats"]["table_count"], 1)

        php_path = (
            OPS_DIR.parent
            / "wordpress"
            / "wp-content"
            / "themes"
            / "vietnamguide-premium"
            / "inc"
            / "guide-content.php"
        )
        php_src = php_path.read_text(encoding="utf-8")
        self.assertIn("vg_try_load_repository_markdown_guide", php_src)
        self.assertIn("recommend", php_src)
        self.assertIn("vg-guide-kicker", php_src)
        self.assertIn("vg-guide-meta", php_src)
        self.assertNotIn("<h2", php_src.lower())

    def test_render_inline_markdown_and_fenced_code_blocks(self):
        import compile_guide_content as compiler

        inline = compiler.render_inline_markdown(
            r"Route A $\rightarrow$ B $\leftrightarrow$ C<br>`code *not* [link](x)` and ***both*** and **bold *italic* inside** and ![Map](https://vietnamguide.net/map.jpg) and [Query](https://vietnamguide.net/?a=1&b=2)"
        )
        self.assertIn("→", inline)
        self.assertIn("↔", inline)
        self.assertIn("<br>", inline)
        self.assertNotIn("&lt;br&gt;", inline)
        self.assertIn("<code>code *not* [link](x)</code>", inline)
        self.assertIn("<strong><em>both</em></strong>", inline)
        self.assertIn("<strong>bold <em>italic</em> inside</strong>", inline)
        self.assertIn('<img src="https://vietnamguide.net/map.jpg" alt="Map"', inline)
        self.assertIn('href="https://vietnamguide.net/?a=1&amp;b=2"', inline)
        self.assertNotIn("&amp;amp;", inline)

        body_html = compiler.compile_markdown_body("```text\nLine 1\nLine 2\n```")
        self.assertIn("vg-code-block", body_html)

    def test_link_hygiene_flags_file_uri_and_relative_internal_links(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            costs_dir = Path(tmpdir) / "costs"
            costs_dir.mkdir(parents=True, exist_ok=True)
            md_file = costs_dir / "vietnam-travel-cost.md"
            md_file.write_text(
                "---\n"
                'title: "Vietnam Travel Cost"\n'
                'slug: "vietnam-travel-cost"\n'
                'route_path: "plan/wrong-route"\n'
                'description: "Valid description"\n'
                'travel_cluster: "national_circuit"\n'
                'last_verified: "2026-10-20"\n'
                'author: "VietnamGuide Editorial Team"\n'
                "reading_time_minutes: 6\n"
                "word_count: 10\n"
                "---\n"
                "See [Local](file:///C:/test.md) and [Hanoi](destinations/hanoi-travel-guide) and [Plan](plan/vietnam-evisa) and [NoSlash](/destinations/hanoi-travel-guide) via A $\\rightarrow$ B — one — two — three.\n"
                "This bustling route architecture serves as a hub.\n"
                "| Col1 | Col2 |\n| :--- | :--- |\n| OnlyOne |\n"
                "## Frequently Asked Questions\n### Only One Question?\nShort answer.\n"
                "## Related Field Guides\n- [Hanoi](/destinations/hanoi-travel-guide/)\n",
                encoding="utf-8",
            )
            rep = auditor.audit_markdown_file(md_file, min_words=5, min_hls=0.0)
            err_text = " | ".join(rep["errors"])
            self.assertIn("does not match relative path 'costs/vietnam-travel-cost'", err_text)
            self.assertIn("file://", err_text)
            self.assertIn("Relative internal link missing leading '/'", err_text)
            self.assertIn("Internal link missing canonical trailing slash", err_text)
            self.assertIn("Raw LaTeX arrow detected", err_text)
            self.assertIn("Malformed Markdown table", err_text)
            self.assertIn("Frontmatter reading_time_minutes", err_text)
            self.assertIn("Insufficient extractable Q&A items under FAQ H2", err_text)
            self.assertIn("Duplicate '## Related ...' H2 section detected", err_text)
            self.assertIn("Excessive em-dash count", err_text)
            self.assertIn("Anti-AI Slop Tier 13", err_text)
            self.assertIn("Insufficient canonical internal links", err_text)

    def test_wave0_expansion_readiness_images_hub_links_aio_and_provisioner(self):
        import tempfile
        from ops.provision_guides_db import build_provision_payload

        # 1. guide-aio.php must check wp-content/content/ (dirname(__DIR__, 3)) for Production /llms-full.txt
        aio_src = (
            OPS_DIR.parent
            / "wordpress"
            / "wp-content"
            / "themes"
            / "vietnamguide-premium"
            / "inc"
            / "guide-aio.php"
        ).read_text(encoding="utf-8")
        self.assertIn("dirname(__DIR__, 3) . '/content/'", aio_src)
        self.assertIn("'/wp-content/content/'", aio_src)

        # 2. Auditor allows local editorial images & canonical non-registry hub/cost/disclosure links
        with tempfile.TemporaryDirectory() as tmpdir:
            plan_dir = Path(tmpdir) / "plan"
            plan_dir.mkdir(parents=True, exist_ok=True)
            md_file = plan_dir / "vietnam-evisa.md"
            md_file.write_text(
                "---\n"
                'title: "Vietnam E-Visa Test"\n'
                'slug: "vietnam-evisa"\n'
                'route_path: "plan/vietnam-evisa"\n'
                'description: "Valid description"\n'
                'travel_cluster: "national_circuit"\n'
                'last_verified: "2026-12-14"\n'
                'author: "VietnamGuide Editorial Team"\n'
                "reading_time_minutes: 1\n"
                "word_count: 35\n"
                "---\n"
                "![Editorial](/wp-content/uploads/editorial-2026/hanoi-hoan-kiem-lake.jpg)\n\n"
                "See [Plan Hub](/plan/), [Travel Cost](/plan/vietnam-travel-cost/), "
                "[Affiliate Disclosure](/affiliate-disclosure/), and [Hanoi](/destinations/hanoi-travel-guide/).\n\n"
                "## Section One\nText 100,000 VND.\n## Section Two\nText.\n## Section Three\nText.\n## Section Four\nText.\n"
                "| A | B |\n| :--- | :--- |\n| 1 | 2 |\n\n"
                "> **Tip:** Note.\n",
                encoding="utf-8",
            )
            dir_rep = auditor.audit_content_directory(Path(tmpdir), min_words=5, min_hls=0.0)
            link_errs = [
                e for r in dir_rep["results"] for e in r["errors"] if "Broken or non-canonical" in e
            ]
            self.assertEqual(link_errs, [], f"Allowed hubs/images were falsely rejected: {link_errs}")

        # 3. Provisioner compiles canonical route payload cleanly without network
        payload = build_provision_payload(routes=["plan/vietnam-evisa"])
        self.assertEqual(len(payload), 1)
        self.assertEqual(payload[0]["parent"], "plan")
        self.assertEqual(payload[0]["slug"], "vietnam-evisa")
        self.assertIn("vg-guide-hero", payload[0]["post_content"])


if __name__ == "__main__":
    unittest.main()
