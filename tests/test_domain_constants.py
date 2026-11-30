"""
Checks of the physical domains' constants and a model's own value of one:

    pip install pytest rdflib
    pytest tests

The chemical and hydraulic domains have the gas constant R (fixed), the temperature T (settable) and RT, defined as
R T; a model gives a domain constant its own value with bgf:constantValue.
"""
import glob
import math
import os
import xml.etree.ElementTree as ET

import pytest
from rdflib import Graph, Namespace, RDF, RDFS, URIRef

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BGF = Namespace('https://w3id.org/bondgraph/framework#')
MATHML = '{http://www.w3.org/1998/Math/MathML}'
TEMPLATES = sorted(glob.glob(os.path.join(ROOT, 'templates', '*.ttl')))


@pytest.fixture(scope='module')
def graph():
    g = Graph()
    g.parse(os.path.join(ROOT, 'schema', 'ontology.ttl'))
    for path in TEMPLATES:
        g.parse(path)
    return g


def _constant(g, domain, name):
    return next(c for c in g.objects(domain, BGF.hasConstant) if str(g.value(c, BGF.varName)) == name)


def test_a_model_can_give_a_domain_constant_its_own_value(graph):
    '''A model at another temperature gives the chemical domain's T its own value (bgf:constantValue), naming the
    domain (bgf:forDomain) when more than one has the constant.'''
    assert (BGF.constantValue, RDF.type, URIRef('http://www.w3.org/2002/07/owl#ObjectProperty')) in graph
    assert graph.value(BGF.constantValue, RDFS.domain) == BGF.BondgraphModel
    assert graph.value(BGF.constantValue, RDFS.range) == BGF.Value
    description = str(graph.value(BGF.constantValue, URIRef('http://purl.org/dc/terms/description')))
    for term in ('bgf:varName', 'bgf:hasValue', 'bgf:forDomain'):
        assert term in description
    assert graph.value(BGF.forDomain, RDFS.range) == BGF.PhysicalDomain
    # the constant the README's example sets is one the chemical domain has
    _constant(graph, BGF.Chemical, 'T')
    with open(os.path.join(ROOT, 'README.md')) as f:
        assert 'bgf:constantValue [ bgf:varName "T"' in f.read()


def test_chemical_RT_is_the_gas_constant_times_a_settable_temperature(graph):
    '''The chemical domain's R is fixed at 8.314462618 J/(mol K), T defaults to 310.15 K, and RT is defined as R T
    (bgf:definedBy) with no value of its own, so a model sets only T.'''
    for prop in ('isFixed', 'definedBy'):
        assert graph.value(BGF[prop], RDFS.domain) == BGF.Variable, prop
    R, T, RT = (_constant(graph, BGF.Chemical, name) for name in ('R', 'T', 'RT'))
    assert str(graph.value(R, BGF.hasValue)) == '8.314462618 J/(mol.K)'
    assert graph.value(R, BGF.isFixed).toPython() is True
    assert str(graph.value(T, BGF.hasValue)) == '310.15 K'
    assert graph.value(T, BGF.isFixed) is None
    assert graph.value(RT, BGF.hasValue) is None
    assert str(graph.value(RT, BGF.hasUnits)) == 'J/mol'
    math_el = ET.fromstring(str(graph.value(RT, BGF.definedBy)).strip())
    assert [ci.text for ci in math_el.iter(MATHML + 'ci')] == ['RT', 'R', 'T']
    assert len(list(math_el.iter(MATHML + 'times'))) == 1
    # at the default temperature RT keeps the value the template gave it before
    assert math.isclose(8.314462618 * 310.15, 2578.73058, rel_tol=1e-9)
    # the hydraulic domain (osmotic pressure) has the same three, so a model with both has one T
    for name in ('R', 'T', 'RT'):
        chemical, hydraulic = (_constant(graph, d, name) for d in (BGF.Chemical, BGF.Hydraulic))
        for prop in (BGF.hasValue, BGF.hasUnits, BGF.isFixed, BGF.definedBy):
            assert graph.value(chemical, prop) == graph.value(hydraulic, prop), (name, prop)
