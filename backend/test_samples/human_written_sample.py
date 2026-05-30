# quick n dirty calculator 
# made by ahmed for school project lol

import math

def calc(a,b,op):
    if op=='+':
        return a+b
    elif op=='-':
        return a-b
    elif op=='*':
        return a*b
    elif op=='/':
        if b==0:
            print("cant divide by zero!!")
            return None
        return a/b
    else:
        print("idk what operation that is")
        return None

def avg(nums):
    s = 0
    for n in nums:
        s += n
    return s/len(nums)

# this function is kinda broken sometimes but whatever
def fib(n):
    if n<=1:
        return n
    a,b = 0,1
    for i in range(2,n+1):
        a,b=b,a+b
    return b

x = float(input("enter first num: "))
y = float(input("enter second num: "))
op = input("enter operation (+,-,*,/): ")

result = calc(x,y,op)
print("result:",result)

mylist = [10,20,30,40,50]
print("average:",avg(mylist))
print("fib(10):", fib(10))

# TODO: add more operations later maybe
# this is v1 ill fix bugs later
