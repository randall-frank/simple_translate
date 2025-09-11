Simple, Local Text Translation
==============================
|pypi| |python| |MIT| |pre-commit| |black| |isort|

.. |pypi| image:: https://img.shields.io/pypi/v/basic_translate.svg?logo=python&logoColor=white
   :target: https://pypi.org/project/basic_translate

.. |python| image:: https://img.shields.io/badge/python-3.11-blue.svg?logo=python
   :target: https://www.python.org/downloads/release/python-3110/

.. |MIT| image:: https://img.shields.io/badge/License-MIT-yellow.svg
   :target: https://opensource.org/licenses/MIT

.. |black| image:: https://img.shields.io/badge/code_style-black-000000.svg
   :target: https://github.com/psf/black

.. |isort| image:: https://img.shields.io/badge/imports-isort-%231674b1.svg?style=flat&labelColor=ef8336
   :target: https://pycqa.github.io/isort/

.. |pre-commit| image:: https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit&logoColor=white
   :target: https://github.com/pre-commit/pre-commit


Overview
--------
The `basic_translate` module and command line application provide the ability
to translate text strings and XLIFF localization files between two languages
using machine learning models. This translation models are executed directly on
local hardware, not in the cloud (although the module will download different
models from the web for specific languages).
The module can be used as a command line tool or as a Python library.

Installation
------------
Currently, no PyPi module has been created, so one must build the module
locally to use it using the developer installation instructions below.

User installation (Future)
~~~~~~~~~~~~~~~~~~~~~~~~~~
Install the latest release from `PyPI <https://pypi.org/project/basic_translate/>`_
with this command:

.. code::

   pip install basic_translate

.. note::

   This command will work when the PyPI module is created.  At present
   it is not functional.


Developer installation
~~~~~~~~~~~~~~~~~~~~~~
If you plan on doing local `basic_translation` *development*, consider
using a `virtual environment <https://docs.python.org/3/library/venv.html>`_.

To clone basic_translation and then install it in a virtual environment, run these
commands (Note: while the module is named `basic_translation`, the repository is
named 'simple_translate'):

.. code::

   git clone https://github.com/randall-frank/simple_translate.git
   cd simple_translation
   pip install virtualenv
   python.exe -m virtualenv venv  # create virtual environment
   source venv/bin/activate  # (.\venv\Scripts\activate.ps1 for Windows PowerShell)
   pip install .[dev]   # install development dependencies

A developer installation allows you to edit `basic_translation` files locally.
Any changes that you make are reflected in your setup after restarting the
Python kernel.

To build and install `basic_translation`, run these commands:

.. code::

   python -m build   # Build
   pip install .[dev]   # Build and install the package


Pre-commit setup
----------------

``pre-commit`` is a multi-language package manager for pre-commit hooks.


To install pre-commit into your git hooks, run this command:

.. code::

   pre-commit install

``pre-commit`` then runs on every commit. Each time you clone a project,
installing ``pre-commit`` should always be the first action that you take.

If you want to manually run all pre-commit hooks on a repository, run this
command:

.. code::

   pre-commit run --all-files

A bunch of formatters run on your source files.

To run individual hooks, use this command, where ``<hook_id>`` is obtained from
from the ``.pre-commit-config.yaml`` file:

.. code::

   pre-commit run <hook_id>

The first time pre-commit runs on a file, it automatically downloads, installs,
and runs the hook.


Command Line Usage
------------------

The simplest use is the command line application. To see the command line
options, run this command (e.g. '.\venv\Scripts\basic_translate.exe'):

.. code:: console

   basic_translate --help

   usage: basic_translate [-h] [-V] [--verbose] [--debug] [--logfile LOGFILE] [--input_file input_xliff_file]
                          [--output_file output_xliff_file] [--src_lang [SRC_LANG]] [--tgt_lang [TGT_LANG]]
                          [--model [MODEL]] [--device [DEVICE]] [--no_escape]

   options:
      -h, --help            show this help message and exit
      -V, --version         show program's version number and exit
      --verbose             Set verbose level output
      --debug               Set debug level output
      --logfile LOGFILE     Log file for verbose output
      --input_file input_xliff_file
                            Filename of a source .xliff file (v1.2) to translate.
      --output_file output_xliff_file
                            Filename of the output .xliff file (v1.2) to generate.
      --src_lang [SRC_LANG]
                            The source language id. The default: 'en'.
      --tgt_lang [TGT_LANG]
                            The target language id. The default: 'en'.
      --model [MODEL]       The translation model to use. The default is 'Helsinki-NLP/opus-mt-{src_lang}-{tgt_lang}'.
                            Another option might be 'facebook/m2m100_418M'.
      --device [DEVICE]     The device to use. The default is 'cpu'. Another option might be 'cuda:0'.
      --no_escape           If set do not escape brace blocks in the source text.

The tool can be run as an interactive translator of text strings.  For
English to French translation, run the command and enter 'Hello'.  Use
ctrl-c to exit:

.. code:: console

   basic_translate --tgt_lang fr --verbose
   INFO:xliff_i18n:Interactive translation mode (en -> fr)
   Hello
   Bonjour.
   INFO:xliff_i18n:Execution complete

This can be used to quickly translate text strings from a text file via stdin.

To translate an XLIFF file, use a command like this (assuming the file
``en.xlf`` contains English text strings and you want to translate them
to Italian in the file ``en_it.xlf``):

.. code:: console

   basic_translate --input_file en.xlf --output_file en_it.xlf --tgt_lang it --verbose
   INFO:xliff_i18n:Converting: en.xlf to en_it.xlf  (en -> it)
   INFO:root:Translating xliff file: en.xlf Helsinki-NLP/opus-mt-en-it(en -> it)
   INFO:root:Generated 355 translations in 103.6 seconds
   INFO:root:Wrote XLIFF file: en_it.xlf
   INFO:xliff_i18n:Execution complete


Model Options
~~~~~~~~~~~~~

By default, the tool will use the 'Helsinki-NLP/opus-mt-{src_lang}-{tgt_lang}'
model.  This works for many language pairs.  Other models are available.
For example, the 'facebook/m2m100_418M' model works for many language pairs.
To use this model, add the ``--model`` option to the command line:

.. code:: console

   basic_translate --input_file en.xlf --output_file en_it.xlf --tgt_lang it --model facebook/m2m100_418M --verbose


Device Options
~~~~~~~~~~~~~~

By default, the tool will use the 'cpu' device.  If you have a CUDA-capable
GPU and the appropriate PyTorch libraries installed, you can use the GPU
device.  To use the GPU, add the ``--device`` option to the command line:

.. code:: console

   basic_translate --input_file en.xlf --output_file en_it.xlf --tgt_lang it --device cuda:0 --verbose

To enabled PyTorch CUDA support, you must install the appropriate
`PyTorch <https://pytorch.org/get-started/locally/>`_ version for your
system.  For example, for CUDA 12.9, a command such as this might be used:

.. code:: console

    pip uninstall -y torch
    pip install torch --index-url https://download.pytorch.org/whl/cu129 --no-cache-dir


Module Usage
------------

The module can be used in Python code.  The following example shows
how to translate a text string from English to Icelandic (is):

.. code:: python

    >>> import os
    >>> os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
    >>> from basic_translate import Translator
    >>> translator = Translator(tgt_lang="is", verbose=True)
    >>> result = translator.tr("Hello")
    >>> print(result)
    Svein


This will use the ``'facebook/m2m100_418M'`` running on the ``'cpu'`` device.
There is also an API for xliff files:

``Translator.tr_xliff(self, infile: str, outfile: str, split: bool = False)``.

The CLI is a simple wrapper around these two APIs.


License
-------
`basic_translate` is licensed under the MIT license.
