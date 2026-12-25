# csvslice-cli

`csvslice` is a small utility for inspecting tabular exports. It keeps rows
whose named columns equal a literal value and then projects only the columns
listed on the command line, so a wide survey file can be reduced to the few
fields a note actually cites.

```
python -m csvslice.cli data.csv --where status=active --columns id,name
```

Predicates are plain string equality and are combined with AND. The header row
is always preserved, and unknown columns are reported on stderr with exit
status 2. Quoted fields are passed through unchanged, and semicolon exports can
be read with `--delimiter ';'`. Tests run with
`python -m unittest discover -s tests`.
