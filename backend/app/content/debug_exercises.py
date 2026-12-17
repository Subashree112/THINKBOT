"""Debugging Lab exercises (Python, Java, C, C++).

SAFETY: student code is NEVER executed. A submission is checked by looking at the
text of the code with regular-expression rules:
  - every pattern in `required` must be found, and
  - no pattern in `forbidden` may be found.
tests/test_content.py proves that fixed code passes the rules, buggy code fails them,
and that the fixed code really compiles and prints `expected_output`.
"""


def D(language, slug, difficulty, title, description, buggy, fixed, hint, explanation,
      id_question, id_options, id_answer, required, forbidden, expected_output):
    return {
        "language": language,
        "slug": slug,
        "difficulty": difficulty,
        "title": title,
        "description": description,
        "buggy_code": buggy.strip("\n"),
        "fixed_code": fixed.strip("\n"),
        "hint": hint,
        "explanation": explanation,
        "identify_question": id_question,
        "identify_options": id_options,
        "identify_correct_index": id_answer,
        "required_patterns": required,
        "forbidden_patterns": forbidden,
        "expected_output": expected_output,  # used by tests only, never sent to students
    }


KIND = "What kind of mistake is this?"
SYNTAX = ["Syntax or compile error", "Logic error", "Runtime error", "No mistake"]

EXERCISES = [
    # ------------------------------------------------------------------ PYTHON
    D("python", "missing-colon", "easy", "The Greeting Function",
      "This program should print 'Hello, Asha'. Instead Python reports a SyntaxError.",
      r'''
def greet(name)
    print("Hello,", name)

greet("Asha")
''', r'''
def greet(name):
    print("Hello,", name)

greet("Asha")
''', "Look at the end of the def line.",
      "A function definition must end with a colon. Without it Python cannot tell where the function header ends.",
      KIND, SYNTAX, 0, [r"def greet\(name\):"], [r"def greet\(name\)\s*$"], "Hello, Asha"),
    D("python", "off-by-one", "easy", "Sum of 1 to 5",
      "This program should print 15 (the sum of 1, 2, 3, 4, 5) but it prints 10.",
      r'''
total = 0
for i in range(1, 5):
    total += i
print(total)
''', r'''
total = 0
for i in range(1, 6):
    total += i
print(total)
''', "range() stops before its end value.",
      "range(1, 5) gives 1, 2, 3, 4 and misses 5. To include 5 the end value must be 6.",
      KIND, SYNTAX, 1, [r"range\(\s*1\s*,\s*6\s*\)"], [r"range\(\s*1\s*,\s*5\s*\)"], "15"),
    D("python", "assign-vs-compare", "easy", "Is it Ten?",
      "This program should print 'Ten' but Python reports a SyntaxError on the if line.",
      r'''
x = 10
if x = 10:
    print("Ten")
''', r'''
x = 10
if x == 10:
    print("Ten")
''', "One equals sign assigns. Which operator compares?",
      "Use == to compare values. A single = assigns a value and is not allowed inside an if condition.",
      KIND, SYNTAX, 0, [r"if x == 10:"], [r"if x = 10"], "Ten"),
    D("python", "missing-return", "medium", "Square of a Number",
      "square(4) should give 16, but the program prints None.",
      r'''
def square(n):
    n * n

print(square(4))
''', r'''
def square(n):
    return n * n

print(square(4))
''', "A function gives back a value only if you ask it to.",
      "Without a return statement a Python function returns None. Add return so the result goes back to the caller.",
      KIND, SYNTAX, 1, [r"return n \* n"], [r"^\s*n \* n\s*$"], "16"),
    D("python", "wrong-average", "medium", "Class Average",
      "The average of 70, 80 and 90 should be 80.0 but the program prints 120.0.",
      r'''
marks = [70, 80, 90]
average = sum(marks) / 2
print(average)
''', r'''
marks = [70, 80, 90]
average = sum(marks) / len(marks)
print(average)
''', "Where does the number 2 come from? How many marks are there?",
      "The average divides the total by how many values there are. Using len(marks) keeps the program correct if the list changes.",
      KIND, SYNTAX, 1, [r"sum\(marks\)\s*/\s*len\(marks\)"], [r"sum\(marks\)\s*/\s*2"], "80.0"),
    # -------------------------------------------------------------------- JAVA
    D("java", "missing-semicolon", "easy", "The Missing Semicolon",
      "This program should print 5, but it does not compile.",
      r'''
public class Main {
    public static void main(String[] args) {
        int x = 5
        System.out.println(x);
    }
}
''', r'''
public class Main {
    public static void main(String[] args) {
        int x = 5;
        System.out.println(x);
    }
}
''', "Check the end of each statement.",
      "Every Java statement must end with a semicolon. The compiler reports the error on the line after the missing one.",
      KIND, SYNTAX, 0, [r"int x = 5;"], [r"int x = 5\s*$"], "5"),
    D("java", "string-equals", "medium", "Are the Words Equal?",
      "Both strings contain 'java', so the program should print Same, but it prints Different.",
      r'''
public class Main {
    public static void main(String[] args) {
        String a = new String("java");
        String b = new String("java");
        if (a == b) {
            System.out.println("Same");
        } else {
            System.out.println("Different");
        }
    }
}
''', r'''
public class Main {
    public static void main(String[] args) {
        String a = new String("java");
        String b = new String("java");
        if (a.equals(b)) {
            System.out.println("Same");
        } else {
            System.out.println("Different");
        }
    }
}
''', "== compares object addresses, not text.",
      "For objects such as String, == checks whether both variables point to the same object. Use equals() to compare the text.",
      KIND, SYNTAX, 1, [r"a\.equals\(b\)"], [r"a\s*==\s*b"], "Same"),
    D("java", "array-bounds", "medium", "Array Out of Bounds",
      "This program should print 6 but it crashes with ArrayIndexOutOfBoundsException.",
      r'''
public class Main {
    public static void main(String[] args) {
        int[] arr = {1, 2, 3};
        int sum = 0;
        for (int i = 0; i <= arr.length; i++) {
            sum += arr[i];
        }
        System.out.println(sum);
    }
}
''', r'''
public class Main {
    public static void main(String[] args) {
        int[] arr = {1, 2, 3};
        int sum = 0;
        for (int i = 0; i < arr.length; i++) {
            sum += arr[i];
        }
        System.out.println(sum);
    }
}
''', "An array of length 3 has indexes 0, 1 and 2.",
      "The last valid index is length - 1. Using <= makes the loop try arr[3], which does not exist.",
      KIND, SYNTAX, 2, [r"i\s*<\s*arr\.length"], [r"i\s*<=\s*arr\.length"], "6"),
    D("java", "type-mismatch", "medium", "Division with Decimals",
      "This program should print 2.5 but the compiler reports 'incompatible types: possible lossy conversion'.",
      r'''
public class Main {
    public static void main(String[] args) {
        int result = 10 / 4.0;
        System.out.println(result);
    }
}
''', r'''
public class Main {
    public static void main(String[] args) {
        double result = 10 / 4.0;
        System.out.println(result);
    }
}
''', "10 / 4.0 produces a decimal. Which type can hold decimals?",
      "Dividing by a double gives a double. An int cannot store 2.5, so the variable must be declared as double.",
      KIND, SYNTAX, 0, [r"double result = 10 / 4\.0;"], [r"int result"], "2.5"),
    D("java", "missing-return", "medium", "The Cube Method",
      "cube(3) should return 27 but the program does not compile: 'missing return statement'.",
      r'''
public class Main {
    static int cube(int n) {
        int c = n * n * n;
    }

    public static void main(String[] args) {
        System.out.println(cube(3));
    }
}
''', r'''
public class Main {
    static int cube(int n) {
        int c = n * n * n;
        return c;
    }

    public static void main(String[] args) {
        System.out.println(cube(3));
    }
}
''', "A method declared as int must hand an int back.",
      "A method with a return type other than void must return a value on every path. Add return c;.",
      KIND, SYNTAX, 0, [r"return c;"], [], "27"),
    # ----------------------------------------------------------------------- C
    D("c", "missing-semicolon", "easy", "Hello with a Missing Semicolon",
      "This program should print Hello, but it does not compile.",
      r'''
#include <stdio.h>

int main(void) {
    printf("Hello\n")
    return 0;
}
''', r'''
#include <stdio.h>

int main(void) {
    printf("Hello\n");
    return 0;
}
''', "Look at the end of the printf line.",
      "Every C statement ends with a semicolon.",
      KIND, SYNTAX, 0, [r'printf\("Hello\\n"\);'], [r'printf\("Hello\\n"\)\s*$'], "Hello"),
    D("c", "assign-in-condition", "medium", "Is x Five?",
      "x is 3, so the program should print 'x is not five' but it prints 'x is five'.",
      r'''
#include <stdio.h>

int main(void) {
    int x = 3;
    if (x = 5) {
        printf("x is five\n");
    } else {
        printf("x is not five\n");
    }
    return 0;
}
''', r'''
#include <stdio.h>

int main(void) {
    int x = 3;
    if (x == 5) {
        printf("x is five\n");
    } else {
        printf("x is not five\n");
    }
    return 0;
}
''', "How many equals signs does a comparison need?",
      "x = 5 assigns 5 to x and the result (5) counts as true. Use == to compare.",
      KIND, SYNTAX, 1, [r"if \(x == 5\)"], [r"if \(x = 5\)"], "x is not five"),
    D("c", "array-bounds", "medium", "Reading Past the Array",
      "The program should print 6, but it reads outside the array and prints a wrong number.",
      r'''
#include <stdio.h>

int main(void) {
    int a[3] = {1, 2, 3};
    int sum = 0;
    for (int i = 0; i <= 3; i++) {
        sum += a[i];
    }
    printf("%d\n", sum);
    return 0;
}
''', r'''
#include <stdio.h>

int main(void) {
    int a[3] = {1, 2, 3};
    int sum = 0;
    for (int i = 0; i < 3; i++) {
        sum += a[i];
    }
    printf("%d\n", sum);
    return 0;
}
''', "Valid indexes for a 3 element array are 0, 1 and 2.",
      "a[3] is outside the array. C does not stop you, so the program reads an unknown value (undefined behaviour).",
      KIND, SYNTAX, 2, [r"i\s*<\s*3"], [r"i\s*<=\s*3"], "6"),
    D("c", "integer-division", "medium", "Average of Two",
      "Sharing 7 items between 2 groups should give an average of 3.5, but the program prints 3.0.",
      r'''
#include <stdio.h>

int main(void) {
    int total = 7;
    int n = 2;
    double avg = total / n;
    printf("%.1f\n", avg);
    return 0;
}
''', r'''
#include <stdio.h>

int main(void) {
    int total = 7;
    int n = 2;
    double avg = (double)total / n;
    printf("%.1f\n", avg);
    return 0;
}
''', "Both numbers are int. What does int / int give?",
      "Dividing two ints throws away the decimal part before it is stored in the double. Cast one operand to double first.",
      KIND, SYNTAX, 1, [r"\(double\)\s*total\s*/\s*n"], [r"=\s*total\s*/\s*n"], "3.5"),
    D("c", "string-compare", "medium", "Comparing Strings",
      "Both strings are 'yes', so the program should print Same, but it prints Different.",
      r'''
#include <stdio.h>

int main(void) {
    char a[] = "yes";
    char b[] = "yes";
    if (a == b) {
        printf("Same\n");
    } else {
        printf("Different\n");
    }
    return 0;
}
''', r'''
#include <stdio.h>
#include <string.h>

int main(void) {
    char a[] = "yes";
    char b[] = "yes";
    if (strcmp(a, b) == 0) {
        printf("Same\n");
    } else {
        printf("Different\n");
    }
    return 0;
}
''', "== compares memory addresses of the arrays. Which library function compares text?",
      "a and b are two different arrays in memory, so a == b is false. strcmp() returns 0 when the text matches (include string.h).",
      KIND, SYNTAX, 1, [r"strcmp\(a,\s*b\)\s*==\s*0", r"#include <string\.h>"], [r"a\s*==\s*b"], "Same"),
    # --------------------------------------------------------------------- C++
    D("cpp", "class-semicolon", "easy", "The Box Class",
      "This program should print 9 but it does not compile.",
      r'''
#include <iostream>

class Box {
public:
    int side = 3;
}

int main() {
    Box b;
    std::cout << b.side * b.side << std::endl;
    return 0;
}
''', r'''
#include <iostream>

class Box {
public:
    int side = 3;
};

int main() {
    Box b;
    std::cout << b.side * b.side << std::endl;
    return 0;
}
''', "Look at the closing brace of the class.",
      "A class or struct definition must end with a semicolon after the closing brace.",
      KIND, SYNTAX, 0, [r"int side = 3;\s*\};"], [], "9"),
    D("cpp", "uninitialised", "medium", "Sum of 1 to 4",
      "The program should print 10, but it prints a random number.",
      r'''
#include <iostream>

int main() {
    int total;
    for (int i = 1; i <= 4; i++) {
        total += i;
    }
    std::cout << total << std::endl;
    return 0;
}
''', r'''
#include <iostream>

int main() {
    int total = 0;
    for (int i = 1; i <= 4; i++) {
        total += i;
    }
    std::cout << total << std::endl;
    return 0;
}
''', "What value does total hold before the loop starts?",
      "A local int is not set to zero automatically. It holds garbage until you assign a value.",
      KIND, SYNTAX, 1, [r"int total = 0;"], [r"int total;"], "10"),
    D("cpp", "swap-by-value", "medium", "Swap Two Numbers",
      "The program should print '2 1' after swapping but it prints '1 2'.",
      r'''
#include <iostream>

void swapValues(int a, int b) {
    int temp = a;
    a = b;
    b = temp;
}

int main() {
    int x = 1, y = 2;
    swapValues(x, y);
    std::cout << x << " " << y << std::endl;
    return 0;
}
''', r'''
#include <iostream>

void swapValues(int& a, int& b) {
    int temp = a;
    a = b;
    b = temp;
}

int main() {
    int x = 1, y = 2;
    swapValues(x, y);
    std::cout << x << " " << y << std::endl;
    return 0;
}
''', "The function works on copies. How can it work on the originals?",
      "Parameters are copied by default. Using references (int&) lets the function change the caller's variables.",
      KIND, SYNTAX, 1, [r"swapValues\(int&\s*a,\s*int&\s*b\)"], [r"swapValues\(int a, int b\)"], "2 1"),
    D("cpp", "vector-bounds", "medium", "Vector Loop",
      "The program should print 6 but it reads past the end of the vector.",
      r'''
#include <iostream>
#include <vector>

int main() {
    std::vector<int> v = {1, 2, 3};
    int sum = 0;
    for (size_t i = 0; i <= v.size(); i++) {
        sum += v[i];
    }
    std::cout << sum << std::endl;
    return 0;
}
''', r'''
#include <iostream>
#include <vector>

int main() {
    std::vector<int> v = {1, 2, 3};
    int sum = 0;
    for (size_t i = 0; i < v.size(); i++) {
        sum += v[i];
    }
    std::cout << sum << std::endl;
    return 0;
}
''', "A vector of size 3 has valid indexes 0 to 2.",
      "v[3] is outside the vector. The condition should be i < v.size().",
      KIND, SYNTAX, 2, [r"i\s*<\s*v\.size\(\)"], [r"i\s*<=\s*v\.size\(\)"], "6"),
    D("cpp", "stray-semicolon", "medium", "Say Hello Three Times",
      "The program should print Hello three times but it prints it only once.",
      r'''
#include <iostream>

int main() {
    for (int i = 0; i < 3; i++);
    {
        std::cout << "Hello" << std::endl;
    }
    return 0;
}
''', r'''
#include <iostream>

int main() {
    for (int i = 0; i < 3; i++) {
        std::cout << "Hello" << std::endl;
    }
    return 0;
}
''', "Look at the end of the for line.",
      "The semicolon after for(...) is an empty loop body. The block below it then runs only once.",
      KIND, SYNTAX, 1, [r"i\+\+\)\s*\{"], [r"i\+\+\)\s*;"], "Hello\nHello\nHello"),
]
