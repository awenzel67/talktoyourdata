# Talk to Your Data

This repository contains sample code in Jupyter notebooks and Python modules for querying local data in SQL databases or JSON files.

The corresponding sample data and test cases can be found in the `data` Git submodule  [text-to-query-benchmark](https://github.com/awenzel67/text-to-query-benchmark).

## Simple AI Agents

Simple AI agents to query your data in natural language:

* **`single_js.ipynb`**: Jupyter notebook showing a LangChain agent talking to your JSON data using JavaScript as the query language.
* **`single_sql.ipynb`**: Jupyter notebook showing a LangChain agent talking to your SQL database using SQL as the query language.

## Benchmarks

Benchmarks of the AI agents:

* **`benchmark_json.py`**: Python module running 100 test cases for the JavaScript agent.
* **`benchmark_sql.py`**: Python module running 100 test cases for the SQL agent.
* **`compare_sql_js.ipynb`**: Jupyter notebook with plots evaluating the SQL and JavaScript agents.

## Models and Requirements

The notebooks and Python modules are written for LangChain in Python using Mistral AI models. To use the notebooks as they are, you need an API key from Mistral AI.

It is also possible to modify the notebooks so that they can be used with other models. Partially tested models include:

* OpenAI: `gpt-5.4-mini`
* Ollama: `gpt-oss:20b`

For Ollama (`gpt-oss:20b`), you will find:

* **`single_js_oss20..ipynb`**: Jupyter notebook showing a LangChain agent talking to your local JSON data using JavaScript as the query language and the OpenAI `gpt-oss:20b` model for local inference.

