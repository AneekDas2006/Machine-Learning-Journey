n = int(input("Enter number of years: "))

year = []
y = []

for i in range(n):
    yr = int(input("Enter year: "))
    val = int(input("Enter value: "))
    year.append(yr)
    y.append(val)

x = []

if n % 2 == 0:
    for i in range(n):
        x.append(2 * i - n + 1)
else:
    for i in range(n):
        x.append(i - n // 2)

sum_y = sum(y)
sum_xy = sum(x[i] * y[i] for i in range(n))
sum_x2 = sum(i * i for i in x)

a = sum_y / n
b = sum_xy / sum_x2

print("\nYear\tY\tX\tTrend")
for i in range(n):
    trend = a + b * x[i]
    print(year[i], "\t", y[i], "\t", x[i], "\t", round(trend, 2))

print("\na =", a)
print("b =", b)

print("Y = ", a, "+", b, "* X")