import argparse
import logging
import os
import sys

from basic_translate import __version__


def run() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version="%(prog)s {version}".format(version=__version__),
    )
    parser.add_argument(
        "--verbose", action="store_true", default=False, help="Set verbose level output"
    )
    parser.add_argument(
        "--debug", action="store_true", default=False, help="Set debug level output"
    )
    parser.add_argument("--logfile", help="Log file for verbose output", default="")
    parser.add_argument(
        "--input_file",
        dest="infile",
        metavar="input_xliff_file",
        default="",
        help="Filename of a source .xliff file (v1.2) to translate.",
    )
    parser.add_argument(
        "--output_file",
        dest="outfile",
        metavar="output_xliff_file",
        default="",
        help="Filename of the output .xliff file (v1.2) to generate.",
    )
    parser.add_argument(
        "--src_lang", default="en", nargs="?", help="The source language id.  The default: 'en'."
    )
    parser.add_argument(
        "--tgt_lang", default="en", nargs="?", help="The target language id.  The default: 'en'."
    )
    parser.add_argument(
        "--model",
        default="Helsinki",
        nargs="?",
        help="The translation model to use.  The default is "
        "'Helsinki-NLP/opus-mt-{src_lang}-{tgt_lang}'.  Another "
        "option might be 'facebook/m2m100_418M'.",
    )
    parser.add_argument(
        "--device",
        default="cpu",
        nargs="?",
        help="The device to use.  The default is 'cpu'.  Another option might be 'cuda:0'.",
    )
    parser.add_argument(
        "--no_escape",
        action="store_true",
        default=False,
        help="If set do not escape brace blocks in the source text.",
    )
    args = parser.parse_args()

    # Set up logging
    level = logging.WARNING
    if args.verbose:
        level = logging.INFO
    if args.debug:
        level = logging.DEBUG
    log = logging.getLogger("xliff_i18n")
    logging.basicConfig(filename=args.logfile, level=level)

    if args.infile:
        log.info(
            f"Converting: {args.infile} to {args.outfile}  ({args.src_lang} -> {args.tgt_lang})"
        )
    else:
        log.info(f"Interactive translation mode ({args.src_lang} -> {args.tgt_lang})")

    # import here to defer loading large modules until we need them
    os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
    from basic_translate.trans_tools import Translator  # noqa: E402

    if level > logging.DEBUG:
        logging.getLogger("tensorflow").setLevel(logging.ERROR)  # To suppress TensorFlow warnings
        logging.getLogger("transformers").setLevel(
            logging.ERROR
        )  # To suppress transformers warnings

    trans = Translator(
        model_name=args.model, device=args.device, src_lang=args.src_lang, tgt_lang=args.tgt_lang
    )
    # batch or interactive mode
    if args.infile:
        trans.tr_xliff(args.infile, args.outfile, split=not args.no_escape)
    else:
        try:
            for input in sys.stdin:
                output = trans.tr(input.strip(), split=not args.no_escape)
                print(output)
        except KeyboardInterrupt:
            pass

    log.info("Execution complete")
    exit(0)


if __name__ == "__main__":
    run()
