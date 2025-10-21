
class Solution: 
    def removeDuplicates(self, nums):
        k=1
        for i in range(1,len(nums)):
            if nums[i]!=nums[i-1]:
                nums[k]=nums[i]
                k=k+1
        return k

s = Solution()
nums = [0,0,1,1,1,2,2,3,3,4]
k = s.removeDuplicates(nums)
print("Unique count:", k)
print("Modified array:", nums[:k])


'''Medium: Two Sum II – Sorted Input 
Problem Statement: 
Given a sorted list nums and a target value target, return the indices (1-based) of two numbers such that they add up to target. Assume exactly one solution exists. Do not use the same element twice. 
Input Explanation: 
nums: Sorted list of integers. 
target: Target sum value. 
Output Explanation: 
List of two integers (1-based indices). 
Examples: 
Input: nums = [2,7,11,15], target = 9 
Output: [1,2] 
Explanation: 2 + 7 = 9. 
 
Input: nums = [1,2,3,4,4,9,56,90], target = 8 
Output: [4,5] 
Explanation: 4 + 4 = 8. 
 
Code Template: 
python '''
class Solution: 
    def twoSum(self, nums, target):
        for i in range(len(nums)):
            for j in range(i+1,len(nums)):
                if nums[i]+nums[j]==target:
                    return {[i,j]}



'''Hard: Subarray with Sum Closest to Target (Home Challenge) 
Problem Statement: 
Given a sorted list of integers nums (can contain negative numbers) and an integer target, find a pair of numbers whose sum is closest to the target. Return their 0-based indices as a list. If multiple pairs have the same difference, return the pair with the smallest first index. 
Input Explanation: 
nums: Sorted list of integers. 
target: Target sum integer. 
Output Explanation: 
List of two integers (0-based indices of closest-sum pair). 
Examples: 
Input: nums = [-7, -3, 2, 5, 10], target = 6 
Output: [2,3] 
Explanation: 2 + 5 = 7, which is closest to 6. 
 
Input: nums = [1, 3, 5, 8, 12], target = 16 
Output: [3,4] 
Explanation: 8 + 12 = 20, difference is 4; 3 + 12 = 15, difference is 1, so 5 + 12 (17, diff 1) is also close, but 3,4 is smallest first index. 
 
Input: nums = [-10, -5, -2, 1], target = -9 
Output: [0,2] 
Explanation: -10 + -2 = -12 (diff 3), -10 + 1 = -9 (diff 0), so [0,3] is correct.'''

def clo(nums, target):
    result=[]
    left=0
    right=len(nums)-1
    closest_diff=float('inf')

    while left<right:
        sum=nums[left]+nums[right]
        diff=abs(sum-target)
        if diff<closest_diff: 
            closest_diff=diff
            result=[left,right]

        if sum>target:
            right-=1
        elif sum<target:
            left+=1
        else:
            return [left,right]
    return result

 
'''Code Template: 
python 
class Solution: 
    def closestPair(self, nums, target): 
        # Two pointer search for closest sum 
        pass 
 
 
Very Hard: Trapping Rain Water (Stretch Home Challenge) 
Problem Statement: 
Given a list of non-negative integers height representing an elevation map, compute how much water it can trap after raining. 
Input Explanation: 
height: List of non-negative integers. 
Output Explanation: 
Integer: total units of trapped water. 
Examples: 
Input: height = [0,1,0,2,1,0,1,3,2,1,2,1] 
Output: 6 
Explanation: Total trapped water is 6 units. 
 
Input: height = [4,2,0,3,2,5] 
Output: 9 
Explanation: Total trapped water is 9 units. 
 
Code Template: 
python 
class Solution: 
    def trap(self, height): 
        # Two pointer water accumulation 
        pass 
 
 '''


            
            
def checkPal(str1):
    left = 0
    right=len(str1)-1
    while(left<right):
        if str1[left]!=str1[right]:
            return False
        left+=1
        right-=1
    return True


    