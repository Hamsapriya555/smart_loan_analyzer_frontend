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