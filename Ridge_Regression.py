#libraries used
import io #allows the program to read and write data in the system
import os #allows the program to interact directly with my operating system
import pandas as pd #allows the program to read the CSVs into tables
from cryptography.fernet import Fernet #encryption tool used to lock and unlock data using a secret key
from sklearn.linear_model import Ridge #the machine learning model (straight line with a ridge penalty)
from sklearn.metrics import mean_absolute_error #measures how far off the predictions are

#checks if there's a secret key already, if not, create a secret key the first time, then reuse it
if not os.path.exists("secret.key"):
    open("secret.key", "wb").write(Fernet.generate_key())
fernet = Fernet(open("secret.key", "rb").read())

#encrypt my private CSV the first time (then move the original csv to another location)
if not os.path.exists("privateDataset5km.enc"):
    open("privateDataset5km.enc", "wb").write(fernet.encrypt(open("privateDataset5km.csv", "rb").read()))

#load the data (private data is decrypted in memory only)
train = pd.read_csv("publicDataset5km.csv")
test = pd.read_csv(io.BytesIO(fernet.decrypt(open("privateDataset5km.enc", "rb").read())))

#rebuild the public seconds from the h:mm:ss text (old seconds column was wrong)
train["elapsed_time_ss"] = pd.to_timedelta(train["elapsed_time_mm_ss"]).dt.total_seconds()

#run times (X) and time (y)
X_train = train[["elapsed_time_ss"]][:-1]
y_train = train["elapsed_time_ss"][1:].values
X_test = test[["elapsed_time_ss"]][:-1]
y_test = test["elapsed_time_ss"][1:].values

#train the straight line
model = Ridge(alpha=1.0)
model.fit(X_train, y_train)
print("Slope:", model.coef_[0])

#test on my sessions
predictions = model.predict(X_test)
print("Average error (seconds):", mean_absolute_error(y_test, predictions))

#predict next session
last_run = test[["elapsed_time_ss"]].tail(1)
next_time = model.predict(last_run)[0]
print(f"Predicted time for session {test['session'].max() + 1}: {next_time:.0f} s ({int(next_time // 60)}:{int(next_time % 60):02d})")