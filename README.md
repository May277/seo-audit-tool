# SEO Audit Tool

A Python script that checks a web page for common on-page SEO problems.

## Checks
Title length, meta description length, H1 count, image alt text, mobile viewport tag and page language.

## Run it
Needs Python 3. No extra packages.

    python seo_audit.py sample.html
    python seo_audit.py https://your-site.com

## Limitations
It reads the HTML the server sends, so content added by JavaScript is not checked.
Length ranges are common guidelines, not Google rules.
