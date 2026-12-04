# Talaxia components

Talaxia's own components for [Talaxia Web Studio](https://github.com/XtreamData), each delivered as a **component
package** (`.tcp`): an administrator adds it in the Ops Center (**Components**), and its components are in every
designer's palette at once. Nothing in the studio is rebuilt, restarted or updated for a new or changed component.

| Folder | Package | Components | Latest |
| --- | --- | --- | --- |
| [parquet](parquet) | `talaxia-parquet` | Parquet Input (tFileInputParquet), Parquet Output (tFileOutputParquet): Apache Parquet files, decimals exact | 1.0.1 |

The components are written with the [Talend Component Kit](https://talend.github.io/component-runtime/) (1.62.1, the
version Talaxie Studio uses): a Maven project per component, with its tests. How each is used is in the studio's user
guide.

## Installing a component

1. Open the component's latest release (**Releases**, tag `<component>-v<version>`, such as `parquet-v1.0.0`) and
   download its `.tcp` file.
2. In the Ops Center, **Components**, add the file. A newer version of the same package replaces the older one.

A package is made for the Talaxie Studio commit that Talaxia's build service uses (`talaxie-commit.txt`); a studio on
another commit refuses it. That commit changes only when Talaxia moves to a newer Talaxie base: the packages are then
made again from the same sources.

## Studio versions

Each component needs at least a studio version (some studio features, such as Read columns from file, came with a
studio release):

| Component | Needs Talaxia Web Studio |
| --- | --- |
| parquet 1.0.0, 1.0.1 | 0.54.0 |

## Making a package

Needs Java 17 or later, Maven and Python 3.

```sh
sh tools/fetch-templates.sh /tmp/talaxie          # Talaxie Studio's generic Component Kit templates, once
python3 tools/package.py parquet /tmp/talaxie dist  # runs the tests, writes dist/talaxia-parquet-<version>.tcp
```

A component's folder holds its Maven project and `package.json`, the package definition: id, name, version, the
components' studio names (t + family + name, such as tFileInputParquet), their palette folder, icons and global
variables (`returns`), and for an input that reads a file, the class that lists the file's columns (`columns`: the
studio's **Read columns from file…**).

## Releasing a component

1. Raise the version in the component's `pom.xml` and `package.json`.
2. Check it against a running studio of the current version: install the package and run the component's check jobs,
   for example `TALAXIA_PASSWORD=... python3 checks/parquet.py dist/talaxia-parquet-1.0.0.tcp` (see `checks/studio.py`
   for the settings). The checks write and read real files through jobs, also with errors, and read other tools' files.
3. Publish a release with the tag `<component>-v<version>`: the Release workflow runs the tests again, makes the package
   and attaches it to the release.

When a new studio version comes out, the checks of every component are run against it.

## Layout

```
parquet/                 the Parquet components: Maven project, package.json, tests (src/test)
checks/                  end-to-end checks against a running studio (studio.py: the client; one script per component)
tools/package.py         makes a component's package
tools/tck.py             the studio specs (settings panel, icons) from the component's catalog
tools/tck-catalog/       the catalog of a Component Kit plugin, as the build service reads it
tools/runtime.txt        the Component Kit runtime jobs need
tools/fetch-templates.sh Talaxie Studio's generic Component Kit templates, which every package carries
talaxie-commit.txt       the Talaxie Studio commit of Talaxia's build service
```

## Licence

[Apache License 2.0](LICENSE). Copyright 2026 XtreamData. The component packages also carry third-party libraries
(Apache Parquet, Apache Hadoop and others), each under its own licence.
