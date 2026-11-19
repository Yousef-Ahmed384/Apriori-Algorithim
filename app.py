import pandas as pd
import matplotlib.pyplot as plt


# load and clean data then put each transaction into set
def load (path):
    df = pd.read_csv(path)

    rows =df["items"].dropna().str.upper().str.replace(" ","").str.split(",")


    transactions=[]
    for row in rows :
        transactions.append(set(row))
    return transactions


# takes itemset then calc its support using <= set operator
def calc_support(itemset,transactions) :
    count = 0
    for t in transactions:
        if itemset <= t:
            count = count+1
    return count /len(transactions)




# get all freq items of size one then put them in dictionary{key:itemset ,val:support}
def find_frequent_singles(min_support,transactions):
    single_items= set.union(*transactions)

    freq_of_size_one={}
    for item in single_items:
        itemset=frozenset([item])
        support =calc_support(itemset,transactions)
        if support >= min_support:
            freq_of_size_one[itemset] = support
    return freq_of_size_one

# takes dict of level k then return dict of level k+1
def generate_frequent_itemsets(prev_frequent , k,minsupport ,transactions):
    items =list(prev_frequent.keys())
    new_frequent={}
    for i in range(len(items)):
        for j in range(i+1,len(items)):
            joinning_set =frozenset(items[i] | items[j])
            if len(joinning_set) !=k :
                continue

            support =calc_support(joinning_set,transactions)
            if support >= minsupport:
                new_frequent[joinning_set] =support

    return new_frequent


# return dictionary of dictionaries
def apriori_algo(min_support,transactions):
    current_frequent =find_frequent_singles(min_support,transactions)

    k=2
    all_freq ={1:current_frequent}
    while current_frequent:
        current_frequent = generate_frequent_itemsets(current_frequent,k,min_support,transactions)
        all_freq[k]=current_frequent
        k=k+1
    return all_freq



def plot_frequent_itemsets(all_frequent):
    itemsets=[]
    values=[]
    for inner_dict in all_frequent.values():
        for key, v in inner_dict.items():
            itemsets.append(", ".join(key))
            values.append(v)

    plt.bar(itemsets, values)
    plt.title("All Frequent items")
    plt.xticks(rotation=45, ha="right")
    plt.show()

# test Apriori
# transactions = load("data.csv")
# all_freq =apriori_algo(0.6,transactions)
# plot_frequent_itemsets(all_freq)


