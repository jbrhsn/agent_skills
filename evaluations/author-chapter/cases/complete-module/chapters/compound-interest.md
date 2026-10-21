# Growing savings: how to compare compound interest accounts

Imagine you have saved up money from a summer job or gifts, and you want to put it in a savings account where it can grow over several years. One bank offers a 5.0% annual interest rate that is paid once at the end of each year. Another bank offers a slightly lower rate of 4.92%, but it pays interest every month.

At first glance, the 5.0% offer looks like the obvious winner because 5.0 is greater than 4.92. However, the second bank pays you interest twelve times a year, and each monthly payment is added to your balance, earning its own interest in all the months that follow. This chapter teaches you how compound interest works, how to use exponents to calculate growth across multiple years, and how to determine exactly which account will leave you with more money.

## Earning interest on interest

When you deposit money into a savings account, that starting sum is called the **principal** (often abbreviated as $P$). In exchange for keeping your money in the bank, the bank pays you a fee called **interest**, expressed as an annual percentage of your principal.

There are two fundamentally different ways interest can be calculated:

- **Simple interest:** You earn interest solely on your original principal. If you deposit \$1,000 at a 5% simple annual rate, you receive 5% of \$1,000—which is \$50—every year. After three years, you have earned \$50 + \$50 + \$50 = \$150 in interest, giving a total of \$1,150. Your interest earnings never change from one year to the next.
- **Compound interest:** At the end of each payment period, the earned interest is added to your account balance. In the next period, the bank calculates interest on the new, larger total. You earn "interest on interest."

Over time, compound interest pulls ahead of simple interest because your money snowballs. The longer money stays invested, the steeper that growth curve becomes.

## Exponents: the mathematical tool for repeated growth

To calculate compound growth easily, we need a clean way to handle repeated multiplication.

Suppose you deposit \$1,000 in an account paying 5% interest compounded once a year. To find 5% of a number, convert the percentage into a decimal by dividing by 100: $5 \div 100 = 0.05$. At the end of the first year, your account holds the original 100% of your money plus an extra 5%, which equals 105% of the starting balance, or $1 + 0.05 = 1.05$.

Calculating year by year:

- **End of Year 1:** $\$1,000 \times 1.05 = \$1,050.00$
- **End of Year 2:** $\$1,050 \times 1.05 = \$1,102.50$ (which is $\$1,000 \times 1.05 \times 1.05$)
- **End of Year 3:** $\$1,102.50 \times 1.05 = \$1,157.63$ (which is $\$1,000 \times 1.05 \times 1.05 \times 1.05$)

Notice that in Year 2, you earned \$52.50 in interest instead of \$50.00, and in Year 3, you earned \$55.13. That extra \$7.63 over three years came entirely from interest earned on previous interest.

Writing out $\times 1.05 \times 1.05 \times 1.05$ is manageable for three years, but writing it thirty times for a thirty-year investment is tedious and error-prone. In mathematics, repeated multiplication is represented with an **exponent** (also called a power), written as a small raised number:

$$1.05^3 = 1.05 \times 1.05 \times 1.05$$

Here, $1.05$ is the **base** (the number being multiplied) and $3$ is the **exponent** (how many copies of the base to multiply together). On most calculators and smartphones, you can compute powers using the $x^y$ button or the `^` symbol. For example, entering `1.05 ^ 3` gives approximately `1.157625`. Multiplying that factor by your starting \$1,000 gives \$1,157.63 directly in one step.

For an account where interest compounds once per year, the balance $A$ after $t$ years is:

$$A = P(1 + r)^t$$

In this formula, $P$ is the principal, $r$ is the annual interest rate as a decimal, and $t$ is the number of years.

## Paying interest each month: frequency and period rates

What happens when a bank advertises an annual interest rate of 4.92% compounded monthly?

A bank compounding monthly does **not** give you 4.92% each month. If it did, your money would more than double in a couple of years. The stated rate is an *annual* rate. To calculate how much interest you receive in a single month, the bank divides the annual rate by 12:

$$\text{Monthly rate} = \frac{r}{12} = \frac{0.0492}{12} = 0.0041 \quad (0.41\%\text{ per month})$$

Each month, your account balance is multiplied by $1 + 0.0041 = 1.0041$.

Because there are 12 months in a year, your balance is multiplied by that monthly factor 12 times each year. In a three-year period, interest compounds $12 \times 3 = 36$ times.

This gives us the general compound interest formula for any compounding frequency:

$$A = P\left(1 + \frac{r}{n}\right)^{nt}$$

The variables represent:

- $A$: the final balance (principal plus accumulated interest).
- $P$: the principal (starting deposit).
- $r$: the nominal annual interest rate written as a decimal (for example, 4.92% becomes 0.0492).
- $n$: the number of compounding periods in one year ($n = 1$ for yearly compounding; $n = 12$ for monthly compounding).
- $t$: the time in years.
- $nt$: the total number of compounding periods over the entire duration ($12 \times 3 = 36$ for monthly compounding over 3 years).

## Worked example: comparing an annual account with a monthly account

Let us compare the two savings accounts introduced earlier. Suppose you invest $P = \$1,000$ for $t = 3$ years.

- **Account A:** 5.0% annual rate, compounded yearly ($n = 1$).
- **Account B:** 4.92% annual rate, compounded monthly ($n = 12$).

### Step 1: Calculate Account A (compounded yearly)

For Account A, $r = 0.05$, $n = 1$, and $t = 3$:

$$A = 1000 \times \left(1 + \frac{0.05}{1}\right)^{1 \times 3} = 1000 \times (1.05)^3$$

Calculating the exponent:

$$(1.05)^3 = 1.05 \times 1.05 \times 1.05 = 1.157625$$

Multiply by the principal:

$$A = 1000 \times 1.157625 = \$1,157.63 \quad (\text{rounded to the nearest cent})$$

Account A yields **\$157.63** in total interest over three years.

### Step 2: Calculate Account B (compounded monthly)

For Account B, $r = 0.0492$, $n = 12$, and $t = 3$:

First find the monthly interest rate:

$$\frac{r}{n} = \frac{0.0492}{12} = 0.0041$$

Next find the total number of compounding periods:

$$nt = 12 \times 3 = 36$$

Now put them into the formula:

$$A = 1000 \times (1 + 0.0041)^{36} = 1000 \times (1.0041)^{36}$$

Using a calculator to compute the exponent:

$$(1.0041)^{36} \approx 1.1587042$$

Multiply by the principal:

$$A = 1000 \times 1.1587042 = \$1,158.70 \quad (\text{rounded to the nearest cent})$$

Account B yields **\$158.70** in total interest over three years.

### Step 3: Compare the outcomes

Account B finishes with \$1,158.70, while Account A finishes with \$1,157.63. Even though Account B's nominal interest rate is 0.08 percentage points lower (4.92% compared to 5.00%), compounding 12 times a year allows its early interest payments to start generating returns right away, earning an extra **\$1.07** over three years.

## Your turn: decide between Account X and Account Y

Now try applying this method to a new comparison.

Suppose you have saved **\$2,000** and plan to leave it untouched in a savings account for **4 years**. You are choosing between two bank offers:

- **Account X:** 4.5% annual interest rate, compounded **yearly**.
- **Account Y:** 4.44% annual interest rate, compounded **monthly**.

Before reading further, take a piece of paper and a calculator. Identify $P$, $r$, $n$, and $t$ for both accounts, calculate each final balance, and decide which account earns more over the four-year period.

*Hint:* Make sure to convert percentages to decimals first ($4.5\% = 0.045$, $4.44\% = 0.0444$). For Account Y, divide the rate by 12 to find the monthly growth factor, and multiply 4 years by 12 to find the total exponent.

---

### Check your calculation and reasoning

Here is the step-by-step breakdown for both accounts:

**Account X (compounded yearly):**
- Principal $P = \$2,000$, annual rate $r = 0.045$, compounding frequency $n = 1$, time $t = 4$ years.
- Total periods $nt = 1 \times 4 = 4$.
- Formula: $A = 2000 \times (1 + 0.045)^4 = 2000 \times (1.045)^4$.
- Growth factor: $(1.045)^4 \approx 1.1925186$.
- Final amount: $2000 \times 1.1925186 = \mathbf{\$2,385.04}$.

**Account Y (compounded monthly):**
- Principal $P = \$2,000$, annual rate $r = 0.0444$, compounding frequency $n = 12$, time $t = 4$ years.
- Monthly rate: $r / 12 = 0.0444 / 12 = 0.0037$.
- Total periods $nt = 12 \times 4 = 48$ months.
- Formula: $A = 2000 \times (1 + 0.0037)^{48} = 2000 \times (1.0037)^{48}$.
- Growth factor: $(1.0037)^{48} \approx 1.1939561$.
- Final amount: $2000 \times 1.1939561 = \mathbf{\$2,387.91}$.

**Conclusion:**
Account Y grows more. It leaves you with **\$2,387.91**, which is **\$2.87** more than Account X's balance of \$2,385.04.

#### Diagnosing common mistakes

If your numbers did not match the results above, check these four common traps:

- **Did you get \$2,360.00 for Account X and \$2,355.20 for Account Y?** You calculated simple interest ($P + P \times r \times t$) instead of compound interest. Simple interest ignores the fact that interest earned in earlier periods generates interest in later periods.
- **Did you get \$16,093.09 for Account Y?** You used $1.0444$ as the monthly factor instead of dividing $0.0444$ by 12. Remember that 4.44% is the rate for an entire year; each individual month receives one twelfth of that rate ($0.37\%$, or $0.0037$).
- **Did you get \$2,029.76 for Account Y?** You divided the rate by 12 to get $0.0037$, but you forgot to multiply the years by 12 for the exponent, using an exponent of 4 instead of 48. Four months of monthly interest will not give you four years of growth.
- **Did you get \$2,379.56 for Account Y?** You treated Account Y as compounding only once per year at 4.44% ($2000 \times 1.0444^4$). You correctly converted the percentage to a decimal, but missed the monthly compounding frequency.

## Practical considerations when choosing savings accounts

Now that you can calculate and compare compound growth, keep in mind a few practical realities that appear when dealing with real banks:

- **Compounding frequency has diminishing returns:** Compounding monthly pays more than compounding yearly, and compounding daily pays slightly more than compounding monthly. However, the gains quickly level off. On a \$1,000 deposit at 5%, compounding daily instead of monthly adds only a few pennies per year. You cannot get infinite money simply by compounding every second.
- **APY (Annual Percentage Yield):** Because comparing different compounding frequencies by hand takes time, banks are often legally required to publish the **APY** (or effective annual rate). APY tells you the actual percentage growth you will experience over one full year after compounding is taken into account. For Account B in our walkthrough, a 4.92% rate compounded monthly has an APY of approximately 5.03%, which immediately makes it clear that it outpaces a flat 5.0% annual rate.
- **Fees, minimum balances, and inflation:** A higher interest rate will not help if an account charges a \$5 monthly maintenance fee, which would wipe out your entire interest profit. Additionally, remember that while compound interest grows the number of dollars in your account, **inflation** (the rising cost of goods and services) slowly reduces what each dollar can buy over time. Always check fee schedules, minimum balance rules, and whether the interest rate is fixed or variable before committing your savings.
