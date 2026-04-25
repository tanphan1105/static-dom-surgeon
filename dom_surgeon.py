"""
dom_surgeon.py
Surgical DOM injection toolkit using BeautifulSoup.
Never let AI rewrite your entire HTML file just to add a button.
Real-world use case: Injected AR badges + CGTrader CTA buttons into 21 product cards
without touching any existing code.
Usage: from dom_surgeon import DOMSurgeon
"""
from bs4 import BeautifulSoup
from pathlib import Path
import re

class DOMSurgeon:
    def __init__(self, html_path: str):
        self.path = Path(html_path)
        self.html = self.path.read_text(encoding='utf-8')
        self.soup = BeautifulSoup(self.html, 'html.parser')
        self.operations_log = []

    def inject_into(self, selector: str, html_to_inject: str, position: str = 'append') -> int:
        """
        Inject HTML into elements matching CSS selector.
        position: 'append' | 'prepend' | 'before' | 'after'
        Returns count of elements modified.
        """
        targets = self.soup.select(selector)
        new_tag = BeautifulSoup(html_to_inject, 'html.parser')
        for el in targets:
            if position == 'append': el.append(new_tag.__copy__())
            elif position == 'prepend': el.insert(0, new_tag.__copy__())
            elif position == 'before': el.insert_before(new_tag.__copy__())
            elif position == 'after': el.insert_after(new_tag.__copy__())
        self.operations_log.append(f"inject_into('{selector}', position='{position}'): {len(targets)} elements modified.")
        return len(targets)

    def add_attribute(self, selector: str, attr: str, value: str) -> int:
        """Add or update an attribute on all matching elements."""
        targets = self.soup.select(selector)
        for el in targets:
            el[attr] = value
        self.operations_log.append(f"add_attribute('{selector}', '{attr}'='{value}'): {len(targets)} elements.")
        return len(targets)

    def remove_style_property(self, selector: str, prop: str) -> int:
        """Surgically remove a specific CSS property from inline style attributes."""
        targets = self.soup.select(selector)
        count = 0
        for el in targets:
            if el.get('style') and prop in el['style']:
                el['style'] = re.sub(rf';?\s*{re.escape(prop)}\s*:[^;]+', '', el['style']).strip(';').strip()
                count += 1
        self.operations_log.append(f"remove_style_property('{selector}', '{prop}'): {count} modified.")
        return count

    def patch_all(self, selector: str, patch_fn) -> int:
        """Apply a custom function to all matching elements. patch_fn receives Tag object."""
        targets = self.soup.select(selector)
        for el in targets:
            patch_fn(el)
        self.operations_log.append(f"patch_all('{selector}'): {len(targets)} elements patched.")
        return len(targets)

    def verify_structure(self, selector: str, expected_children: list) -> bool:
        """Verify DOM structure integrity after surgery."""
        targets = self.soup.select(selector)
        for el in targets:
            for child_selector in expected_children:
                if not el.select(child_selector):
                    print(f"  ⚠ Structure check FAILED: '{child_selector}' missing in '{selector}'")
                    return False
        return True

    def save(self, output_path: str = None):
        """Save the modified HTML."""
        out = Path(output_path) if output_path else self.path
        out.write_text(str(self.soup), encoding='utf-8')
        print(f"  ✅ Saved to: {out}")
        print(f"\n  Operations log ({len(self.operations_log)}):")
        for op in self.operations_log:
            print(f"    - {op}")

# === EXAMPLE USAGE ===
if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python dom_surgeon.py <path/to/index.html>")
        print("\nExample (Inject AR badge into all product cards):")
        print('  surgeon = DOMSurgeon("index.html")')
        print('  surgeon.inject_into(".product-card", \'<span class="ar-badge">AR Ready</span>\', "prepend")')
        print('  surgeon.add_attribute("img.product-img", "loading", "lazy")')
        print('  surgeon.save("index_patched.html")')
        sys.exit(0)
    surgeon = DOMSurgeon(sys.argv[1])
    print(f"Loaded {sys.argv[1]}: {len(surgeon.soup.find_all())} total elements.")
    print("DOMSurgeon ready. Import and use in your own script.")
