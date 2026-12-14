"""Compile fixed synthetic language examples and check lexical analyzer limits."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from verify_classfiles import check_classes

ROOT = Path(__file__).resolve().parents[2]
ANALYZER = ROOT / "plugins/dependency-analyzer/analyzer.py"

SHARED = """package demo.shared;
public record Data(String text) {}
"""
JAVA17 = '''package demo.app;
import demo.shared.Data;
public class Example {
    sealed interface Message permits Text {}
    record Text(String value) implements Message {}
    public String show(Object value) {
        if (value instanceof Data data) return data.text();
        return """
            package fake;
            import fake.Example;
            """;
    }
}
'''
JAVA21 = '''package demo.app;
import demo.shared.Data;
public class Example {
    public String show(Object value) {
        return switch (value) {
            case Data(String text) -> text;
            default -> "unknown";
        };
    }
}
'''
MODULE_IMPORT = '''package demo.app;
import module java.base;
public class Modules { public int count() { return List.of("one").size(); } }
'''
COMPACT = '''void main() { System.out.println("synthetic"); }
'''


def run(command, expected=0):
    result = subprocess.run(list(map(str, command)), capture_output=True, text=True, timeout=60, check=False)
    if result.returncode != expected:
        raise ValueError("unexpected status from " + str(command[0]) + "\n" + result.stdout + result.stderr)
    return result


def write(root, name, text):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", type=int, required=True, choices=(17, 21, 25))
    args = parser.parse_args()
    release = args.release
    print(run(["javac", "-version"]).stdout.strip())
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        examples = [("stable17", JAVA17)]
        if release >= 21:
            examples.append(("stable21", JAVA21))
        for name, source in examples:
            directory = root / name
            shared = write(directory, "demo/shared/Data.java", SHARED)
            app = write(directory, "demo/app/Example.java", source)
            classes = root / (name + "-classes")
            classes.mkdir()
            run(["javac", "--release", release, "-d", classes, shared, app])
            check_classes(classes, release, ["demo/shared/Data.class", "demo/app/Example.class"])
            result = run([sys.executable, ANALYZER, directory])
            graph = json.loads(result.stdout)
            if (graph["schema_version"] != 2
                    or [(edge["source"], edge["target"]) for edge in graph["edges"]] != [("java:demo.app", "java:demo.shared")]
                    or "java:fake" in graph["nodes"] or graph["unresolved_imports"]):
                raise ValueError("unexpected lexical graph for " + name)
            print(name + ": explicit import observed; no semantic analysis claimed")
        if release == 25:
            for name, source, filename, classfile, diagnostic in (
                ("module-import", MODULE_IMPORT, "demo/app/Modules.java", "demo/app/Modules.class", "unsupported Java import syntax"),
                ("compact-source", COMPACT, "Compact.java", "Compact.class", "missing or unsupported Java package"),
            ):
                directory = root / name
                source_path = write(directory, filename, source)
                classes = root / (name + "-classes")
                classes.mkdir()
                run(["javac", "--release", "25", "-d", classes, source_path])
                check_classes(classes, 25, [classfile])
                result = run([sys.executable, ANALYZER, directory], expected=2)
                if result.stdout or diagnostic not in result.stderr:
                    raise ValueError("unsupported syntax was not rejected without partial output")
                print(name + ": compiled with Java 25; lexical analysis rejected unsupported evidence")


if __name__ == "__main__":
    main()
