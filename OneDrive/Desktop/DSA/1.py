'''1. Write a program to generate prime numbers from 1 to 10,000 that end with 9. Once the prime numbers are generated, display the numbers between 0 to 99 and the count of the prime numbers. Similarly do this for each set of 100 as shown below:
 
Number of prime numbers from 0 to 99 = 5                                                                                
19  29  59  79  89             
 
Number of prime numbers from 0 to 99 = 5                                                                                
19  29  59  79 89 '''

def isPrime(n):
        for i in range(2,int((n)**0.5)+1):
            if n%i==0 :
                  return False
        return True

for n in range(1,99):
      if n % 10==9:   
        if isPrime(n):
             print(n) 



                    





    
    