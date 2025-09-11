import logging
import sys
import time

from PySide6 import QtXml
from transformers import pipeline, set_seed


class Translator:
    """
    A class for translating text using pre-trained models from Hugging Face's transformers library.
    """

    def __init__(
        self,
        model_name: str = "facebook/m2m100_418M",
        device: str = "cpu",
        src_lang: str = "en",
        tgt_lang: str = "en",
    ) -> None:
        """
        Create a translation pipeline.  The model must be specified as well as the source
        and target languages.

        Cuda 12.9 torch note:
            pip install torch --index-url https://download.pytorch.org/whl/cu129 --no-cache-dir

        :param model_name: The model to use. The default is "facebook/m2m100_418M".
            "Helsinki" may also be specified for "Helsinki-NLP/opus-mt-<src>-<tgt>".
        :type model_name: str
        :param device: The device to use, e.g., "cpu" or "cuda:0".  The default is "cpu".
        :type device: str
        :param src_lang: Source language code, e.g., "fr" for French. The default is "en".
        :type src_lang: str
        :param tgt_lang: Target language code, e.g., "fr" for French. The default is "en".
        :type tgt_lang: str
        """
        self._src_lang = src_lang
        self._tgt_lang = tgt_lang
        if self._src_lang == self._tgt_lang:
            model_name = (
                "facebook/m2m100_418M"  # 'en' to 'en' is a no-op and Helsinki doesn't support it
            )
        model = model_name
        if model == "Helsinki":
            model = f"Helsinki-NLP/opus-mt-{self.src_lang}-{self.tgt_lang}"
            self._pipe = pipeline("translation", model=model, device=device)
        else:
            self._pipe = pipeline(
                "translation",
                model=model,
                device=device,
                src_lang=self.src_lang,
                tgt_lang=self.tgt_lang,
            )
        set_seed(42)
        self._count = 0
        self._model = model

    @property
    def count(self) -> int:
        """
        The number of translations performed by this instance.
        :return: The number of translations
        :rtype: int
        """
        return self._count

    @property
    def src_lang(self) -> str:
        """
        The source language code.
        :return: The source language code
        :rtype: str
        """
        return self._src_lang

    @property
    def tgt_lang(self) -> str:
        """
        The target language code.
        :return: The target language code
        :rtype: str
        """
        return self._tgt_lang

    @property
    def model(self) -> str:
        """
        The model name.
        :return: The model name
        :rtype: str
        """
        return self._model

    def tr(self, s: str, split: bool = False) -> str:
        """
        Translate text from source language to target language.

        :param s: The string to translate
        :type s: str
        :param split: If True, preserve brace groups (do not translate). The default is False.
        :type split: bool
        :returns: Translated text
        :rtype: str
        """
        # if the string contains an '_' and no spaces, don't translate it
        if "_" in s and " " not in s:
            return s
        output = ""
        if not split:
            output = self._pipe(
                s,
                max_length=2048,
                num_return_sequences=1,
                tgt_lang=self.tgt_lang,
                src_lang=self.src_lang,
            )[0]["translation_text"]
        else:
            # split into brace and non-brace parts
            parts = []  # [(str, is_brace), ...]
            part = ""
            in_brace = False
            for c in s:
                if c == "{":
                    if part:
                        parts.append((part, False))
                    part = c
                    in_brace = True
                elif c == "}":
                    part += c
                    parts.append((part, True))
                    part = ""
                    in_brace = False
                else:
                    part += c
            if part:
                parts.append((part, in_brace))
            # Translate and reassemble
            for p, is_brace in parts:
                if is_brace:
                    output += p
                else:
                    # extract the leading and trailing whitespace (we need to preserve it)
                    leading_ws = ""
                    trailing_ws = ""
                    core_text = p
                    while core_text and core_text[0].isspace():
                        leading_ws += core_text[0]
                        core_text = core_text[1:]
                    while core_text and core_text[-1].isspace():
                        trailing_ws = core_text[-1] + trailing_ws
                        core_text = core_text[:-1]
                    translated = ""
                    if core_text:
                        translated = self._pipe(
                            core_text,
                            max_length=4096,
                            num_return_sequences=1,
                            tgt_lang=self.tgt_lang,
                            src_lang=self.src_lang,
                        )[0]["translation_text"]
                    output += leading_ws + translated + trailing_ws
        self._count += 1
        return output

    def tr_xliff(self, infile: str, outfile: str, split: bool = False) -> None:
        """
        Translate an XLIFF file from source language to target language.
        :param infile: The input XLIFF filename
        :type infile: str
        :param outfile: The output XLIFF filename
        :type outfile: str
        :param split: If True, preserve brace groups (do not translate). The default is False.
        :type split: bool
        """
        try:
            with open(infile, "rb") as fp:
                source_xml = fp.read()
        except Exception:
            logging.error(f"reading source file: {infile}")
            sys.exit(1)
        doc = QtXml.QDomDocument()
        ok, msg, line, col = doc.setContent(source_xml)
        if not ok:
            logging.error(f"parsing source file line {line}, column {col}: {msg}")
            sys.exit(1)
        # Find <xliff><file><body> elements
        xliff = doc.firstChildElement("xliff")
        if xliff.isNull():
            logging.error(f"no xliff element found in translation file: {infile}")
            sys.exit(1)
        file_elem = xliff.firstChildElement("file")
        if file_elem.isNull():
            logging.error(f"no file element found in translation file: {infile}")
            sys.exit(1)
        file_elem.setAttribute("source-language", self.src_lang)
        file_elem.setAttribute("target-language", self.tgt_lang)
        logging.info(
            f"Translating xliff file: {infile} {self.model}({self.src_lang} -> {self.tgt_lang})"
        )
        body = file_elem.firstChildElement("body")
        if body.isNull():
            logging.error(f"no body element found in translation file: {infile}")
            sys.exit(1)
        # Walk the strings...
        start_time = time.time()
        trans_unit = body.firstChildElement("trans-unit")
        while not trans_unit.isNull():
            source = trans_unit.firstChildElement("source")
            if not source.isNull():
                target = trans_unit.firstChildElement("target")
                if target.isNull():
                    # create new translation
                    target = doc.createElement("target")
                    trans_unit.appendChild(target)
                    text_node = doc.createTextNode("")
                    target.appendChild(text_node)
                out_text = self.tr(source.text(), split=split)
                if not outfile:
                    # no output file, so output the translation to stdout
                    print(f"Src: {source.text()}\nOut: {out_text}\n")
                logging.debug(f"Translated: {source.text()} -> {out_text}")
                target.firstChild().setNodeValue(out_text)
            trans_unit = trans_unit.nextSiblingElement("trans-unit")
        end_time = time.time()
        # Write the target file
        if outfile:
            try:
                with open(outfile, "wb") as fp:
                    fp.write(bytes(doc.toString(), "UTF-8"))
                    fp.close()
            except Exception:
                logging.error(f"writing target file: {outfile}")
                sys.exit(1)
        # Done!
        logging.info(f"Generated {self.count} translations in {end_time - start_time:.1f} seconds")
        logging.info(f"Wrote XLIFF file: {outfile}")


if __name__ == "__main__":
    translator = Translator(model_name="Helsinki", tgt_lang="fr")
    text = "Hello, how are you?"
    translated_text = translator.tr(text)
    print(f"Original: {text}")
    print(f"Translated: {translated_text}")
