from d10z.graph import Graph, parse_connection_entry
from d10z.cli import run_from_args, build_parser
import json


def test_graph_operations_create_and_remove():
    graph = Graph()
    graph.add_node("core")
    graph.add_connection("core", "edge")
    graph.add_connection("edge", "db", bidirectional=False)
    assert graph.neighbors("core") == ["edge"]
    assert graph.has_connection("edge", "db")
    assert not graph.has_connection("db", "edge")

    graph.remove_connection("edge", "db", bidirectional=False)
    graph.remove_node("db")
    assert "db" not in graph.to_dict()


def test_parse_connection_entry_variants():
    assert parse_connection_entry("a:b") == ("a", "b", True)
    assert parse_connection_entry("a->b") == ("a", "b", False)
    assert parse_connection_entry(["a", "b", False]) == ("a", "b", False)
    assert parse_connection_entry({"source": "a", "target": "b"}) == ("a", "b", True)


def test_cli_combines_plan_and_arguments(tmp_path):
    plan = {
        "add_nodes": ["core", "edge"],
        "connect": ["core:edge"],
    }
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(json.dumps(plan), encoding="utf-8")

    parser = build_parser()
    args = parser.parse_args([
        "--plan",
        str(plan_path),
        "--add-node",
        "db",
        "--connect",
        "edge->db",
    ])
    graph = run_from_args(args)
    assert graph.has_connection("core", "edge")
    assert graph.has_connection("edge", "db")
    assert not graph.has_connection("db", "edge")
