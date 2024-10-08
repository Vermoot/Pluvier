#!/usr/bin/python
# coding: utf-8
import sys
import re
import numpy as np
import json

from src.steno import Steno
from src.log import Log

Log.activate = False  # logging prints hundreds of lines per word
from src.dicoverbs import Dico_Verbs
from src.word import Word


Dico_Verbs().generate()
