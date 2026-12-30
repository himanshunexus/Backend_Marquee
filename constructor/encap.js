class BankAccount{
  customerName 
  accountNumber 
  #balance = 0

  constructor(customerName, balance=0){
    this.customerName = customerName
    this.accountNumber = Date.now()
    this.#balance = balance
  }

  deposit(amount){
    this.#balance += amount
  }

  withdraw(amount){
    this.#balance -= amount
  }
  setBalance(amount){
    this.#balance = amount
  }

  getBalance(){
    return this.#balance
  }
}


class CurrentAccount extends BankAccount{
  constructor(customerName,balance,branch){
    super(customerName,balance)
    this.branch = branch
  }

  takeBusinessLoan(amount){
    console.log("Taking Loan: "+ amount)
  }
}

class SavingAccount extends BankAccount{
  constructor(customerName,balance,branch){
    super(customerName,balance)
    this.branch = branch
  }

  takePersonalLoan(amount){
    console.log("Taking Loan: "+ amount)
  }
}


const rakesh = new BankAccount("rakesh",1000)
console.log(rakesh)

// rakesh.#balance = 5000

rakesh.setBalance("hello")
rakesh.getBalance()