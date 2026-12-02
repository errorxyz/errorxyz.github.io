# Gaurav Jain — Portfolio + Blog

Static site. No frameworks, no build dependencies beyond Python + `markdown`.

## Structure

```
portfolio/
├── index.html          # Main portfolio page (hand-edited directly)
├── build.py             # Build script — compiles posts/*.md into output/
├── posts/                # Write your blog posts here as Markdown
│   ├── blog1.md
│   └── blog2.md
├── templates/
│   ├── post.html         # Template wrapping each individual post
│   └── blog.html          # Template for the /blog.html listing page
└── output/                # Generated — this is what you deploy
    ├── index.html
    ├── blog.html
    └── blog/
        └── <slug>.html (one per post)
```

## Adding a new blog post

1. Create a new file in `posts/`, e.g. `posts/my-new-post.md`
2. Add frontmatter at the top:

   ```
   ---
   title: "My Post Title"
   date: 2026-06-16
   tags: [security, python]
   description: One-sentence summary shown on the listing page.
   ---

   Your markdown content starts here. Headers, code blocks, links,
   bold/italic, lists — all standard markdown works.
   ```

3. Run the build:

   ```
   pip install markdown
   python build.py
   ```

4. Your post is now at `output/blog/my-post-title.html` (slug auto-generated
   from the title) and automatically appears on `output/blog.html`, newest first.

5. **Optional:** to feature it on the homepage "latest notes" section, manually
   add a `<a class="blog-row">` block in `index.html`'s `#writing` section
   (this is intentionally hand-curated, not auto-injected, so you control
   what's highlighted on the homepage).

## Deploying

The `output/` folder is a fully static site — drop it on GitHub Pages, Netlify,
Vercel, or any static host. `index.html` is the homepage, everything else is
relative to that root.

## Editing the main portfolio page

`index.html` at the project root is hand-maintained (experience, projects,
skills, contact info). The build script copies it into `output/` untouched —
it doesn't template or regenerate it. Edit it directly for resume updates.
