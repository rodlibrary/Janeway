# Public Annotation

A Janeway plugin by Rod Library that lets readers highlight and comment on article pages with [Hypothesis](https://web.hypothes.is/). It is off by default and is turned on per journal.

![Public Annotation settings](../../../docs/mockups/public-annotation/public-annotation-settings.png)

## Turning it on

1. Run `python3 manage.py install_plugins` once on each server, then restart Janeway.
2. In the journal, go to **Manager → Plugins → Public Annotation** (`/<journal>/plugins/public-annotation/`). Only editors, journal managers and staff can open this page.
3. Tick **Turn on public annotation**, choose when other readers' highlights show, and save.

Article pages then load the Hypothesis sidebar in the Rod Library purple. It works in the OLH, clean and material themes. The material theme gained the `article_js_block` hook that the other two already had, so this plugin can add its script there too.

## For readers and classes

- Readers need a free Hypothesis account to annotate. Anyone can read public annotations.
- Annotations are stored by Hypothesis, not Janeway. Mention Hypothesis in the journal's privacy policy before turning this on.
- An instructor can create a private Hypothesis group for a class and share its invitation link. Members post to the group, and only they see its notes. This works as a class reading group.

## Why not the OLH annotators plugin

OLH's [annotators](https://github.com/openlibhums/annotators) plugin does the same job. When tested on our Django 5.2 build, it worked in the OLH and clean themes but not material. It also didn't meet our security requirements for who can change its settings. This plugin replaces it.

## Tests

```bash
python3 src/manage.py test plugins.public_annotation.tests.test_public_annotation
```
