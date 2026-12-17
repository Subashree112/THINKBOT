"""Basic programming multiple-choice questions used in Mock Tests.

Format: (question, [options], index_of_correct_option, explanation)
"""

PROGRAMMING_QUESTIONS = {
    "python": [
        ("What does print(2 ** 3) show in Python?", ["6", "8", "9", "23"], 1, "** is the power operator: 2 to the power 3 is 8."),
        ("What is len([1, 2, 3, 4][1:3])?", ["1", "2", "3", "4"], 1, "The slice [1:3] is [2, 3], which has 2 items."),
        ("What does print(\"ab\" * 3) show?", ["ab3", "ababab", "ab ab ab", "An error"], 1, "Multiplying a string repeats it."),
        ("Which keyword defines a function in Python?", ["func", "define", "def", "function"], 2, "Python functions start with def."),
    ],
    "java": [
        ("Which is the correct entry point of a Java program?", ["public void main()", "public static void main(String[] args)", "static main()", "void run()"], 1, "The JVM looks for public static void main(String[] args)."),
        ("What is the value of int x = 7 / 2; in Java?", ["3.5", "3", "4", "2"], 1, "Integer division drops the decimal part."),
        ("Which keyword creates a new object in Java?", ["make", "create", "new", "object"], 2, "Objects are created with new."),
        ("What is the default value of each element in a new int array?", ["null", "0", "1", "undefined"], 1, "int array elements start at 0."),
    ],
    "c": [
        ("Which function prints formatted text in C?", ["cout", "print", "printf", "echo"], 2, "printf from stdio.h prints formatted output."),
        ("What does printf(\"%d\", 7 % 3); print?", ["0", "1", "2", "3"], 1, "7 divided by 3 leaves remainder 1."),
        ("On most modern systems, what is sizeof(int) in C?", ["1 byte", "2 bytes", "4 bytes", "8 bytes"], 2, "An int is usually 4 bytes."),
        ("What marks the end of a C string?", ["A newline", "The null character", "A space", "A semicolon"], 1, "Strings end with the null character '\\0'."),
    ],
    "cpp": [
        ("Which operator sends data to std::cout?", [">>", "<<", "->", "::"], 1, "The insertion operator << is used with cout."),
        ("After std::vector<int> v = {1, 2}; v.push_back(3); what is v.size()?", ["2", "3", "4", "1"], 1, "The vector now holds 1, 2 and 3."),
        ("Which symbol declares a reference parameter in C++?", ["*", "@", "&", "#"], 2, "int& x declares a reference."),
        ("After int a = 5; int &r = a; r = 9; what is a?", ["5", "9", "0", "14"], 1, "r is another name for a, so a becomes 9."),
    ],
    "general": [
        ("What is the worst-case time complexity of linear search on n items?", ["O(1)", "O(log n)", "O(n)", "O(n^2)"], 2, "You may have to check every item."),
        ("Binary search requires the data to be:", ["Sorted", "Unique", "Positive", "Even"], 0, "Binary search halves a sorted range each step."),
        ("Which data structure follows First In, First Out (FIFO)?", ["Stack", "Queue", "Tree", "Graph"], 1, "A queue serves the oldest item first."),
        ("What does a compiler do?", ["Runs code line by line only", "Translates source code into machine code", "Draws the user interface", "Stores data"], 1, "A compiler translates a whole program into machine code."),
    ],
}

PROGRAMMING_TOPIC_TITLES = {
    "python": "Python",
    "java": "Java",
    "c": "C",
    "cpp": "C++",
    "general": "Programming Basics",
}
