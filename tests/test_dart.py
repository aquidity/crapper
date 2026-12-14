from crapper.languages.dart import functions_in_source


def test_decision_points_in_a_function():
    source = """
int grade(int x, int y) {
  if (x > 0 && y > 0 || x == y) {
    return 1;
  } else if (y > 2) {
    return 2;
  }
  for (var i = 0; i < 3; i++) {}
  for (var j in [1]) {}
  while (x < 1) {}
  do {} while (x < 2);
  try {} catch (e) {}
  var n = x > 1 ? 1 : 2;
  var m = x ?? 0;
  var k = x?.abs();
  return n + m + k;
}
"""
    [fn] = functions_in_source(source, "lib/db.dart")
    # 1 + if, else if, &&, ||, for, for-in, while, do, catch, ?:, ??, ?.
    assert (fn.name, fn.complexity) == ("grade", 13)


def test_collection_if_and_for_count():
    source = """
List<int> pick(bool a, List<int> xs) {
  return [if (a) 1, for (var x in xs) x];
}
"""
    [fn] = functions_in_source(source, "lib/db.dart")
    assert fn.complexity == 3


def test_switch_counts_each_case_but_not_default():
    source = """
int sw(int x) {
  switch (x) {
    case 1: return 1;
    case 2: return 2;
    default: return 0;
  }
}

String label(int x) => switch (x) { 1 => 'one', 2 => 'two', _ => 'many' };
"""
    sw, label = functions_in_source(source, "lib/db.dart")
    assert (sw.name, sw.complexity) == ("sw", 3)
    assert (label.name, label.complexity) == ("label", 3)


def test_closures_and_local_functions_stay_in_the_enclosing_function():
    source = """
void run(List<int> xs) {
  xs.forEach((x) { if (x > 0) print(x); });
  var f = () { while (true) {} };
  void inner() { if (xs.isEmpty) {} }
}
"""
    [fn] = functions_in_source(source, "lib/db.dart")
    # 1 + if + while + inner's if
    assert (fn.name, fn.complexity) == ("run", 4)


def test_top_level_namespace_is_the_library_path():
    [fn] = functions_in_source("int a() => 1;\n", "lib/db.dart")
    assert (fn.namespace, fn.name, fn.language, fn.path) == (
        "lib/db",
        "a",
        "dart",
        "lib/db.dart",
    )


def test_class_method_is_path_dot_class():
    source = """
class Db {
  int size() => 1;
  static int count(int a) { if (a > 0) return a; return 0; }
}
"""
    size, count = functions_in_source(source, "lib/db.dart")
    assert (size.namespace, size.name, size.complexity) == ("lib/db.Db", "size", 1)
    assert (count.namespace, count.name, count.complexity) == ("lib/db.Db", "count", 2)


def test_constructors_are_ignored():
    source = """
class Db {
  Db(int a) { if (a > 0) {} }
  Db.named();
  int size() => 1;
}
"""
    assert [fn.name for fn in functions_in_source(source, "lib/db.dart")] == ["size"]


def test_mixin_and_extension_members_are_entries():
    source = """
mixin M on Object {
  int m(int x) { if (x > 0) return 1; return 0; }
}
extension E on int {
  int twice() => this * 2;
}
"""
    m, twice = functions_in_source(source, "lib/db.dart")
    assert (m.namespace, m.name, m.complexity) == ("lib/db.M", "m", 2)
    assert (twice.namespace, twice.name, twice.complexity) == ("lib/db.E", "twice", 1)


def test_wildcard_case_in_a_switch_statement_is_not_counted():
    source = """
void t(int x) {
  switch (x) {
    case 1: break;
    case _: break;
  }
}
"""
    [fn] = functions_in_source(source, "lib/db.dart")
    assert fn.complexity == 2
