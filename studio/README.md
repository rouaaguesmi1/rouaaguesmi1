# Studio

This folder draws the profile README. Nothing here runs when someone opens the profile: GitHub only shows the finished SVG files in `assets/`.

| To change | Edit | Then run |
| :--- | :--- | :--- |
| Words, roles, projects, technologies | `content.py` | `python studio/build.py && python studio/readme.py` |
| Colours, type, the eye | `kit.py` | the same two commands |
| The activity panel | `stats.py` | nothing, the workflow redraws it every day |

Install once with `pip install -r studio/requirements.txt`.

- Text is converted to outlines, because an SVG shown as an image cannot load fonts.
- Every drawing has a phone version, and respects "reduce motion".
- To add a project, add it to `PROJECTS`, write its scene in `build.py`, and add its repository in `readme.py`.

Fonts: Unbounded and Instrument Sans, both under the SIL Open Font License (see `fonts/`). Technology icons: Simple Icons (CC0). The icons remain trademarks of their owners.
