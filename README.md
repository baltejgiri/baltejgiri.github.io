# baltejgiri.com

My networking notes and blog posts. Built with [Hugo](https://gohugo.io) and the [Hextra](https://github.com/imfing/hextra) theme.

Run it on your own computer (needs Hugo extended 0.172.4):

```bash
git clone --recurse-submodules https://github.com/baltejgiri/baltejgiri.github.io
cd baltejgiri.github.io
hugo server
```

Start a new notes page:

```bash
hugo new content --kind chapter notes/course/name.md
```

Every push is built and checked. A push to `main` also goes live.
