'''Write a program to print numbers from 1 to 30 but skip numbers that are multiples of 3.
Loop type: for
Range: 1–30
Condition: Skip multiples of 3
Control: continue'''

for i in range(1,31):
    if i % 3 ==0:
        continue
    else:
        print(i)


'''Write a program to compute the factorial of a number entered by the user using a while loop.
Loop type: while
Input: Single integer
Operation: Multiply decreasing values
Output: Factorial value'''


def fact(n):
    fac=1
    for n in range(n,1,-1):
        fac=fac*n
    return fac
n = int(input("enter num:"))
print(fact(n))



'''Write a program that generates multiplication tables for all numbers from 1 to 10 using nested loops.
Outer loop: Numbers 1–10
Inner loop: Multipliers 1–10
Output: Full tables'''

for i in range(1,11):
    for j in range(1,11):
        print(f"{i}X{j}=",i*j)


'''Write a program that asks the user to enter a number and searches for it in the list [10, 20, 30, 40, 50]. If found, print 'Number found' and stop the loop immediately. Otherwise, print 'Number not found'.
Loop type: for
Data: Fixed list
Control: break
Output: Found or not found'''


lst=[10, 20, 30, 40, 50]
user_in=int(input("enter num:"))
while True:
    if user_in in lst:
        print(f"number found in the list")
        break
    else:
         print(f"NOT FOUND")
         break
    


'''Write a program that takes a string input and prints the characters in reverse order using a loop.
Input: String
Loop type: for or while
Operation: Reverse traversal
Output: Reversed string'''



user_in=input("enter string:")
for i in user_in[::-1]:
    print(i)


user_in=input("enter string:")
right=len(user_in)-1
rev_string=""
while right>=0:
    rev_string=rev_string+user_in[right]
    right=right-1
print(rev_string)




    




'''Write a program to print all prime numbers between 1 and 100 using nested loops.
Outer loop: Numbers 2–100
Inner loop: Divisor checks
Output: List of primes'''

for i in range(2,101):
    for n in range(2,int(i**0.5)):
        if i % n == 0:
            break
        
        print(i)






'''Write a program to print a diamond-shaped star (*) pattern for a given number of rows.
Input: Odd number of rows
Outer loop: Increasing + decreasing halves
Inner loops: Spaces + stars
Output: Symmetrical diamond
For example, if the user enters 5:'''


'''Write a program to print a hollow square pattern with diagonals using stars (*).
Input: Size of square
Outer loop: Rows
Inner loop: Columns with conditions
Output: Hollow square with diagonals
Example: if size = 5'''

'''Write a program where the computer generates a random number between 1 and 50, and the user must guess it until correct.
Loop type: while True
Input: User guess
Control: break when correct
Output: Correct guess message'''


'''Write a program to add two 2D matrices of equal size using nested loops. Print the resulting matrix after addition.
Input: Two matrices (same dimensions)
Outer loop: Rows
Inner loop: Columns
Output: Result matrix'''

'''Write a program that prints numbers in a spiral inside an N×N grid. Example for N = 4:1  2  3  412 13 14  511 16 15  610  9  8  7
Input: Size N
Operation: Spiral traversal
Control: Nested loops with boundaries
Output: Spiral matrix'''









    


