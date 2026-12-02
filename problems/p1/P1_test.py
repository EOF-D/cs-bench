import unittest
from unittest import mock
import io
import os

import random
import sys

from functions import *

class TestInput(unittest.TestCase):
    def test(self):
        random.seed(0)
        sys.stdin = open("sample-game-inputs.txt","r")
        with open("sample-game-out.txt","r") as f:
            sample = f.read()
        with mock.patch('sys.stdout', new=io.StringIO()) as fake_out:
            game()
            self.assertEqual(fake_out.getvalue(), sample)

if __name__ == '__main__':
    unittest.main()
