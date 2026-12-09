# Platform decisions

## Astro plus MDX on GitHub Pages is the publishing stack

**Id:** b054f742-8a6a-4be6-a94c-e975d3d2a577
**Type:** decision
**Status:** active
**Evidence:** confirmed
**Source:** maintainer direction, Dec 2026 (site build-out)
**Revisit when:** a needed feature cannot be expressed as a static Astro page, or Pages limits block growth

**Decision:** the blog is an Astro static site with MDX pages, built in
GitHub Actions and deployed to GitHub Pages from `dist/`. Components
(`Callout`, `VideoCard`, figure components, `Icon`) provide the visual
system. The PDF print source lives in `pdf-source/` outside the site build.

**Reason:** MDX gives the best rendering per component: callouts, video
cards with thumbnails, styled tables, and SVG figures without duplicated
HTML. Astro builds fast, needs no server, and the existing
`deepseek`/`glm` agent lanes in OpenCode can edit MDX directly. GitHub
Pages gives a free HTTPS subdomain under the maintainer account `psadi`,
with the repo itself as the archive.

**Rejected alternative:** Jekyll. Capable, but themes look dated next to
custom MDX components, and the Ruby toolchain adds a second runtime to an
otherwise Node-only stack for no gain here.

**Rejected alternative:** plain HTML or Markdown files only. The first
version shipped that way. It looked bland, needed hand-written components
in markup, and made tables plus video cards brittle to edit.

**Rejected alternative:** a hosted blogging platform (Medium, dev.to,
Hashnode) as the canonical home. Discovery is nice there, but long
reference tables, SVG diagrams, and downloadable PDFs are first-class here
and compressed or stripped there. Cross-posting excerpts that link back
remains welcome; canonical stays on Pages.

## GitHub Pages is canonical, GitLab Pages stays a documented alternative

**Id:** b4b1f32d-b733-41dd-b3bf-8a9e82c2d6f6
**Type:** decision
**Status:** superseded
**Superseded by:** 350b0a06-be71-444b-adc3-abc2c30f314f
**Evidence:** confirmed
**Source:** maintainer choice, Dec 2026
**Revisit when:** the audience or identity moves to GitLab, or a custom
domain makes the host interchangeable

**Decision:** GitHub Pages hosts the live site. A GitLab Pages job
(`.gitlab-ci.yml`) remains in the repo so the same content can move hosts
by changing CI only.

**Reason:** the two hosts are functionally identical for a static site.
GitHub won on discovery for a public research blog, an already
authenticated account, and a committed Actions workflow that was verified
end to end (build, deploy, live 200s).

**Rejected alternative:** GitLab Pages as canonical. Nothing broken with
it - the config is kept working - but splitting the audience reference
across two hosts helps nobody. One canonical URL, one documented escape
hatch.
