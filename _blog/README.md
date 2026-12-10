Drafts for the Writing pages. Jekyll ignores this folder (leading underscore).
One HTML fragment per post, named by slug, e.g. `temporal-context.html`:

    title: What a wordlist cannot tell you about memory
    date: 2026-12-10
    summary: One sentence shown under the title and on the index.
    ---
    <p>Body HTML. Use h2 for sections, ul for lists, and
    <div class="sup-note"><p>…</p></div> for a callout.</p>

Then run `python3 _tools/make_blog.py` to write blog.html and blog/<slug>.html.
Preview a draft without publishing: `python3 _tools/make_blog.py --preview draft.html /tmp/out`.
