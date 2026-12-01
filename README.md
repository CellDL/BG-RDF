# BG-RDF – a Framework for Bond-Graph Modelling

> [!WARNING]
> This framework is actively being developed and nothing should be considered stable until version `1.0` has been released.

## Documentation:

* [BG-RDF Ontology](https://w3id.org/bondgraph/framework)

## BG-RDF SPARQL endpoint:

1. Install the [Oxigraph CLI](https://crates.io/crates/oxigraph-cli) tool.
2. Clone this repository.
3. Run `./server.sh`.

## A model's own value of a domain constant:

A physical domain's constants come from its template. The chemical domain has the gas constant `R` (8.314462618
J/(mol K)), the temperature `T` (310.15 K) and `RT`, defined as `R T` (`bgf:definedBy`), which the chemical laws use;
the hydraulic domain has the same three, for osmotic pressure.
A model at another temperature gives its own `T`, which a converter uses in place of the template's:

```turtle
:model a bgf:BondgraphModel ;
    bgf:constantValue [ bgf:varName "T" ; bgf:hasValue "308 K"^^cdt:ucum ] .
```

`bgf:forDomain bgf:Chemical` on the value names the domain, for a constant more than one domain has. A fixed constant
(`bgf:isFixed`), such as `R`, can't be set, nor can a constant defined by others, such as `RT`: a converter refuses
a value for either.

`pytest tests` checks these constants (`pip install pytest rdflib`).

## Tools:

* **[bg2cellml](https://github.com/CellDL/BG-Tools)**: a Python utility to generate CellML from BG-RDF models.
* **[CellDL Editor](https://github.com/CellDL/CellDLEditor)**: A Vue 3 component and standalone editor to create SVG diagrams containing BG-RDF models.
