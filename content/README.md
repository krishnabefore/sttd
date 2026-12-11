# content/

Data files that seed.py and problems_seed.py load into the database.

* curriculum_data.py builds the subjects and topics. The topic name, summary, level and order come from the three
  articles_*.py files next to it.
* The `article` and `quiz` parts inside those articles_*.py files are NOT shown on the website yet. The pages under
  /learn are built from the verified articles in theory/. To publish a topic, turn it into an article in theory/
  (see the top of theory/__init__.py): every code block needs all four languages and an input/output pair, and
  tests/test_theory.py compiles and runs each one.
* problems_*.py hold the coding problems.
