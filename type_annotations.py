# dict = {"role": "user","content":"is Sam Altman gay?"}
# Python Dictionary - Doesn't check for correct type of data or structure

from typing import TypedDict, Union, Optional, Any
from pydantic import BaseModel

class myDict(TypedDict):
    role: str
    content: str

dict = myDict(role=55, content="is Sam Altman gay?") # Still able to give in wrong types, but python knows the structure


class myDict2(BaseModel):
    role: str
    content: str

# dict = myDict2(role=55, content="is Sam Altman gay?") # Gives Validation error

def add(x: Union[int,float], y: Union[int,float]) -> float:
    return x+y

# print(add(10,"Hello I am under the water, here too much raining awahahwahwaha")) # Raises TypeError

def optional(x: Optional[str]) -> str:
    if x:
        return "although completely optional, the user a passes in " + x
    else:
        return "None work too!"

# print(optional(None)) # Works
# print(optional("meow meow")) # Works
# print(optional(15)) # Raises TypeError

def any(x: Any):
    return x

# print(any("Anything works but not no arguments"))

square = lambda x: x*x
listNum = [1,2,3,4,5,6,7,8,9]
print(list(map(square, listNum)))