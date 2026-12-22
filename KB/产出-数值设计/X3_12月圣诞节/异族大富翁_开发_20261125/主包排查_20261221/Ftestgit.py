from fbase import *
import os
print((old/'.git/objects/info/alternates').read_text()[:240])
print((out/'.git/objects/info/alternates').read_text()[:240])
print(local('diff','--cached','--name-only')[:350])
print(local('rev-parse','HEAD'))
