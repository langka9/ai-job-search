---
title: Building a one-page Chinese CV with the resume-chinese photo template
date: 2026-11-30
category: developer-experience
module: cv
problem_type: developer_experience
component: cv_templates
severity: low
applies_when:
  - "Converting an existing Chinese CV to templates/cv/resume-chinese/resume-photo.tex"
  - "Keeping a personal portrait while removing the sample school logo and social footer"
  - "A Chinese graduation date overflows in the template's dateRange macro"
tags: [cv, chinese, latex, xelatex, photo-template, windows]
---

# Building a one-page Chinese CV with the resume-chinese photo template

## Context

The `resume-chinese` template's photo example includes an avatar, a sample Imperial College logo, a social-link footer, and separate `setting.cls` and `body.tex` files. Its `\dateRange` macro sizes the second date field to the width of the first; this can overflow when the end date contains Chinese text such as `（预计）`.

## Guidance

- Use the photo example's top-right TikZ placement, replace its sample avatar with `assets/my_picture.jpg`, and omit the sample college-logo node and footer input when the requested design is portrait-only.
- Keep the template's `setting.cls` and its `Font/` assets beside each CV entry point. Use the repo's shared `cv/assets` and `cv/fonts` resources rather than copying personal image/font files.
- Make `\dateRange` flexible (`#1 -- #2`) instead of forcing the end date into the start date's width. Keep role-specific target text and contact details in the header.
- For dense source CVs, tune the local class copy's base size, line spacing, margins, and section spacing; preserve the existing content while checking the one-page target.
- Compile with XeLaTeX. Run it twice for TikZ page positioning, render the PDF with PyMuPDF, check page count and photo placement, then use `pdftotext -enc UTF-8 -layout` to verify literal contact details and the text layer.
- On Windows without symlink privilege, directory junctions can point to shared local resources. Ignore the linked resource directories so Git does not report their contents as duplicate files; use symbolic links where available if the links must be portable.

## Related

- [CV content and per-job resource links](../conventions/cv-content-and-symlink-policy.md)
- [Visual PDF verification on Windows](pdf-visual-verification-windows.md)
