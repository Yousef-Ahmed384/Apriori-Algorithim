# import pandas as pd
# import matplotlib.pyplot as plt
# from itertools import islice, combinations
#
#
# # load and clean data then put each transaction into set
# def load (path):
#     df = pd.read_csv(path)
#
#     rows =df["items"].dropna().str.upper().str.replace(" ","").str.split(",")
#
#
#     transactions=[]
#     for row in rows :
#         transactions.append(set(row))
#     return transactions
#
#
# # takes itemset then calc its support using <= set operator
# def calc_support(itemset,transactions) :
#     count = 0
#     for t in transactions:
#         if itemset <= t:
#             count = count+1
#     return count /len(transactions)
#
#
#
#
# # get all freq items of size one then put them in dictionary{key:itemset ,val:support}
# def find_frequent_singles(min_support,transactions):
#     single_items= set.union(*transactions)
#
#     freq_of_size_one={}
#     for item in single_items:
#         itemset=frozenset([item])
#         support =calc_support(itemset,transactions)
#         if support >= min_support:
#             freq_of_size_one[itemset] = support
#     return freq_of_size_one
#
# # takes dict of level k then return dict of level k+1
# def generate_frequent_itemsets(prev_frequent , k,minsupport ,transactions):
#     items =list(prev_frequent.keys())
#     new_frequent={}
#     for i in range(len(items)):
#         for j in range(i+1,len(items)):
#             joinning_set =frozenset(items[i] | items[j])
#             if len(joinning_set) !=k :
#                 continue
#
#             support =calc_support(joinning_set,transactions)
#             if support >= minsupport:
#                 new_frequent[joinning_set] =support
#
#     return new_frequent
#
#
# # return dictionary of dictionaries
# def apriori_algo(min_support,transactions):
#     current_frequent =find_frequent_singles(min_support,transactions)
#
#     k=2
#     all_freq ={1:current_frequent}
#     while current_frequent:
#         current_frequent = generate_frequent_itemsets(current_frequent,k,min_support,transactions)
#         all_freq[k]=current_frequent
#         k=k+1
#     return all_freq
#
#
#
# def plot_frequent_itemsets(all_frequent):
#     itemsets=[]
#     values=[]
#     for inner_dict in all_frequent.values():
#         for key, v in inner_dict.items():
#             itemsets.append(", ".join(key))
#             values.append(v)
#
#     plt.bar(itemsets, values)
#     plt.title("All Frequent items")
#     plt.xticks(rotation=45, ha="right")
#     plt.show()
#
#
# # ==================================== 2. Represent Frequent in form of Association Rule & Extract the Strong Rules =================================
#
# def generate_AssocRule(all_freq):
#     rules = []
#     for numOfLevel,level in all_freq.items(): # numOfLevel -> 1,2,  Level -> {{A},{A,B},...}
#         if numOfLevel < 2:
#             continue
#         for itemset in level: # Level -> {{A},{A,B},...}
#             for j in range(1,len(itemset)):
#                 for antecedent in combinations(itemset, j):  # Combinations(Itemset,NumOfItems) to generate Subsets from a Certain (Itemset), each subset contain (NumOfItems) Items
#                     antecedent=frozenset(antecedent)
#                     consequent=itemset-antecedent
#                     rules.append((antecedent,consequent))
#     print(f"✨✨✨✨✨✨✨ All Association Rules are: ✨✨✨✨✨✨✨")
#     for x in rules:
#         print(f" {x[0]} ---> {x[1]}")
#
#
#     return rules
#
#
#
# def generate_Strong_Rule(AllAssocRules,min_confidence,all_frequent):
#
#     strong_rules = []
#     for rule in AllAssocRules:
#         antecedent=rule[0]
#         consequent=rule[1]
#         itemset=antecedent | consequent
#
#         antecedent_support=all_frequent.get(len(antecedent),{}).get(antecedent)
#         itemset_support=all_frequent.get(len(itemset),{}).get(itemset)
#
#         confidence = itemset_support/antecedent_support
#
#         if confidence>=min_confidence:
#             strong_rules.append((antecedent,consequent,confidence))
#
#     print("✨✨✨✨✨✨✨ Strong Rules are: ✨✨✨✨✨✨✨")
#     for strong in strong_rules:
#         print(f" {strong[0]} ---> {strong[1]}")
#         print(f"confidence is {strong[2]:.2f}")
#
#     print("Thanks For your Time 😊")
#
#     return strong_rules
#
#
#
#
#
#
#
#
#
#
#
#
# # test Apriori 😍
#
#
# # transactions = load("data.csv")
# # all_freq =apriori_algo(0.6,transactions)
# # print(all_freq)
# #plot_frequent_itemsets(all_freq)
# # print("+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++")
# #generate_combinatons(all_freq,transactions)
# # print("+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++")
# # AllAssocRules=generate_AssocRule(all_freq)
# # generate_Strong_Rule(AllAssocRules,0.7,all_freq)


import pandas as pd
import matplotlib.pyplot as plt
from itertools import islice, combinations


# load and clean data then put each transaction into set
def load(path):
    if path.lower().endswith((".xls", ".xlsx")):
        df = pd.read_excel(path)
    elif path.lower().endswith(".csv"):
        df = pd.read_csv(path)

    rows = df["items"].dropna().str.upper().str.replace(" ", "").str.split(",")
    transactions = []
    for row in rows:
        transactions.append(set(item.strip() for item in row))
    return transactions


# takes itemset then calculate its support using <= set operator
def calc_support(itemset, transactions):
    count = 0
    for t in transactions:
        if itemset <= t:
            count = count + 1
    return count / len(transactions) if transactions else 0


# get all freq items of size one then put them in dictionary{key:itemset ,val:support}
def find_single_frequent_items(min_support, transactions):
    single_items = set.union(*transactions)

    frequent_single_items = {}
    for item in single_items:
        itemset = frozenset([item])
        support = calc_support(itemset, transactions)
        if support >= min_support:
            frequent_single_items[itemset] = support
    return frequent_single_items


# takes dict of level k then return dict of level k+1
def generate_frequent_itemsets(prev_frequent, k, min_support, transactions):
    items = list(prev_frequent.keys())
    new_frequent = {}
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            joinning_set = frozenset(items[i] | items[j])
            if len(joinning_set) != k:
                continue

            support = calc_support(joinning_set, transactions)
            if support >= min_support:
                new_frequent[joinning_set] = support

    return new_frequent


# return dictionary of dictionaries
def apriori_algo(min_support, transactions):
    current_frequent = find_single_frequent_items(min_support, transactions)

    k = 2
    all_freq = {1: current_frequent}
    while True:
        current_frequent = generate_frequent_itemsets(current_frequent, k, min_support, transactions)
        if (not current_frequent):
            break
        all_freq[k] = current_frequent
        k += 1
    return all_freq


def plot_frequent_itemsets(frequent_items):
    itemsets = []
    values = []
    for inner_dict in frequent_items.values():
        for key, v in inner_dict.items():
            itemsets.append(", ".join(key))
            values.append(v)

    plt.bar(itemsets, values)
    plt.title("All Frequent items")
    plt.xticks(rotation=45, ha="right")
    plt.show()


# ==================================== 2. Represent Frequent in form of Association Rule & Extract the Strong Rules =================================

def generate_association_rules(frequent_items):
    rules = []
    for numOfLevel, level in frequent_items.items():  # numOfLevel -> 1,2,  Level -> {{A},{A,B},...}
        if numOfLevel < 2:
            continue
        for itemset in level:  # Level -> {{A},{A,B},...}
            for j in range(1, len(itemset)):
                for antecedent in combinations(itemset,
                                               j):  # Combinations(Itemset,NumOfItems) to generate Subsets from a Certain (Itemset), each subset contain (NumOfItems) Items
                    antecedent = frozenset(antecedent)
                    consequent = itemset - antecedent
                    rules.append((antecedent, consequent))
    print(f"✨ All Association Rules are: ✨")
    for x in rules:
        print(f" {set(x[0])} -> {set(x[1])}")
    return rules


def generate_strong_rules(association_rules, min_confidence, frequent_items):
    strong_rules = []
    for rule in association_rules:
        antecedent = rule[0]
        consequent = rule[1]
        itemset = antecedent | consequent

        antecedent_support = frequent_items.get(len(antecedent), {}).get(antecedent)
        itemset_support = frequent_items.get(len(itemset), {}).get(itemset)

        confidence = itemset_support / antecedent_support

        if confidence >= min_confidence:
            strong_rules.append((antecedent, consequent, confidence))

    print("✨ Generating Strong Rules are: ✨")
    for strong in strong_rules:
        print(f" {set(strong[0])} -> {set(strong[1])} ", end="")
        print(f"Confidence = {strong[2]:.2f}")

    return strong_rules


# ======================================= Calculate Lift ======================================= #


def calculate_lift(frequent_items):
    freq_items = []
    freq_single_items = frequent_items[1]
    for key in range(2, len(frequent_items) + 1):
        freq_items.append(frequent_items[key])

    print("\n===== Lift Equation Results =====\n")
    for multi_item_sets in freq_items:
        for item in multi_item_sets:
            numerator = multi_item_sets[item]
            print(f"For Item Set: {set(item)} Support = ", end="")
            print(numerator)
            denominator = 1
            for singleItem in item:
                print(f"For Item: {singleItem} Support = ", end="")
                support = freq_single_items[frozenset({singleItem})]
                print(support)
                denominator *= support
            lift = numerator / denominator
            print(f"Lift for Previous Item sets is {lift}")
            if (lift > 1):
                print("The previous action has POSITIVE Correlation")
            elif (lift < 1):
                print("The previous action has NEGATIVE Correlation")
            else:
                print("The previous action occurs Independently / NO RELATION")
            print("===========\n")


# ======================================= Displaying Frequent Items for all levels ======================================= #

def display_frequent_items(freqItems):
    for level in freqItems:
        print(f"Frequent Item Sets of Size {level}:")
        for item_set in freqItems[level]:
            print(f"{set(item_set)}, Support = {freqItems[level][item_set]}")
        print("=====================================")


def main():
    transactions = load("data.csv")
    while True:
        answer=input("Do You want to try Again? (y/n): ").lower()
        if answer == "y":
            min_support = float(input("Enter accurate & real Minimum Support: "))
            min_confidence = float(input("Enter accurate & real Minimum Confidence: "))
            frequentItems = apriori_algo(min_support, transactions)
            display_frequent_items(frequentItems)
            calculate_lift(frequentItems)
            plot_frequent_itemsets(frequentItems)
            print("+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++\n")
            association_rules = generate_association_rules(frequentItems)
            print("\n+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++\n")
            generate_strong_rules(association_rules, min_confidence, frequentItems)
        elif answer == "n":
            break
        else:
            print("Please Enter y or n")




main()