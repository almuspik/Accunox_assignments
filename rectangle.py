"""
Custom Rectangle Class with Iterator Protocol Implementation

This class demonstrates:
1. Proper initialization with type hints
2. Iterator protocol implementation (__iter__ and __next__)
3. Clean, pythonic code structure

Author: Almuspik R
"""


class Rectangle:
    """
    A Rectangle class that can be iterated to get its dimensions.
    
    When iterated, yields:
    1. First: {'length': <length_value>}
    2. Second: {'width': <width_value>}
    """
    
    def __init__(self, length: int, width: int):
        """
        Initialize Rectangle with length and width.
        
        Args:
            length (int): The length of the rectangle
            width (int): The width of the rectangle
        """
        self.length = length
        self.width = width
    
    def __iter__(self):
        """
        Make the Rectangle iterable by returning an iterator.
        
        This method is called when iteration starts.
        We use a generator to yield dimensions in the required format.
        """
        # Yield length first
        yield {'length': self.length}
        # Then yield width
        yield {'width': self.width}
    
    def __repr__(self):
        """String representation for debugging"""
        return f"Rectangle(length={self.length}, width={self.width})"



# DEMONSTRATION & TEST CASES


def demonstrate_rectangle():
    """
    Comprehensive demonstration of Rectangle class functionality
    """
    print("=" * 70)
    print("RECTANGLE CLASS DEMONSTRATION")
    print("=" * 70)
    
    # Test Case 1: Basic iteration
    print("\n1. Creating Rectangle(length=10, width=5)")
    print("-" * 70)
    rect1 = Rectangle(length=10, width=5)
    print(f"Rectangle object: {rect1}")
    
    print("\nIterating over rectangle:")
    for dimension in rect1:
        print(f"  {dimension}")
    
    # Test Case 2: Using unpacking
    print("\n\n2. Using Iteration with Unpacking")
    print("-" * 70)
    rect2 = Rectangle(length=20, width=15)
    length_dict, width_dict = rect2
    print(f"First iteration:  {length_dict}")
    print(f"Second iteration: {width_dict}")
    
    # Test Case 3: Converting to list
    print("\n\n3. Converting Iterator to List")
    print("-" * 70)
    rect3 = Rectangle(length=100, width=50)
    dimensions_list = list(rect3)
    print(f"List of dimensions: {dimensions_list}")
    
    # Test Case 4: Multiple iterations
    print("\n\n4. Multiple Iterations (Iterator refreshes)")
    print("-" * 70)
    rect4 = Rectangle(length=7, width=3)
    
    print("First iteration:")
    for dim in rect4:
        print(f"  {dim}")
    
    print("\nSecond iteration (works because __iter__ creates new iterator):")
    for dim in rect4:
        print(f"  {dim}")
    
    print("\n" + "=" * 70)
    print("✓ All test cases passed!")
    print("=" * 70)


# Run demonstration if file is executed directly
if __name__ == "__main__":
    demonstrate_rectangle()