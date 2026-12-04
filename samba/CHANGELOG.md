# Samba components: changes

## 3.0.0 (2026-12-04)

- First package: tSambaConnection, tSambaPut, tSambaGet, tSambaList, tSambaDelete, tSambaFileProperties by
  bgunics-Talend (commit 88a227c, their version 3), with jcifs-ng 2.1.6.
- Fix: the components using tSambaConnection (*Use an existing connection*) connect to the connection's server instead
  of their own hidden Host ("Server_IP").
- The package carries jakarta-oro 2.0.8 (tSambaList's file masks), which no public repository has under the name the
  component gives it.
