import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix 
import joblib
import os

os.makedirs('outputs', exist_ok=True) 

df = pd.read_csv('data/fleet_cleaned.csv', parse_dates=['date']) 
df = df.dropna(subset = ['efficiency_score']) #Drops all the null values
df = df[df['date'] <= '2024-06-30']

#print(df.shape) 
#print(df.columns.to_list()) #Shows all the colums in your csv so that you know what you can add to your model

#This is to create a target variable
average_score = df['efficiency_score'].mean()
#print(f"Fleet average efficiency score: {average_score:.2f}")
df['high_performer'] = (df['efficiency_score'] >= average_score).astype(int)
#print(df['high_performer'].value_counts())

#Preparing the data for the model
features = ['km_driven', 'fuel_per_km', 'delivery_time_mins', 'packages_delivered', 'customer_rating', 'vehicle_type', 'road_type'] #List of columns we are giving to the model to learn 
df_model = df[features].copy() #Makes a copy of the columns in the features list and puts it in a dataframe called df_model
df_model = pd.get_dummies(df_model, columns=['vehicle_type', 'road_type']) #This is to convert the categorical variables into numerical variables that the model can understand. It creates new columns for each category in the 'vehicle_type' and 'road_type' columns, and fills them with 0s and 1s to indicate the presence of each category.
target = df['high_performer'] #target is what we want the model to predict
#print(df_model.columns.to_list())
#print(df_model.shape)#prints the number of rows and columns in the df_model dataframe

#Traning and test sets 
X = df_model #X is always the input data that we have given to the model
y = target #y is always the target variable that we want the model to predict
X_train, X_test, Y_train, Y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42
    )#Takes 20% for testing and 80% for traning, random_state is to make sure that we get the same split every time we run the code
#print(f"Training set size: {len(X_train)}") #prints the number of rows in the training set
#print(f"Test set size: {len(X_test)}") #prints the number of rows in the test set

#Traning the model
model = RandomForestClassifier(n_estimators=100, random_state=42) #n_estimators is the number of trees in the random forest, random_state is to make sure that we get the same results every time we run the code
model.fit(X_train, Y_train) #This is where the model learns from the training data. It looks at the features in X_train and the corresponding target values in Y_train to find patterns and relationships that it can use to make predictions.
#print("Model training successful.")

#Evaluating the model
y_pred = model.predict(X_test) #This is where the model makes predictions on the test set. It looks at the features in X_test and uses the patterns and relationships it learned during training to predict the target values for those features. The predicted values are stored in y_pred.
#print(classification_report(Y_test, y_pred)) #This is where we evaluate the performance of the model. It compares the predicted values in y_pred with the actual target values in Y_test and calculates various metrics such as precision, recall, f1-score, and support for each class (0 and 1 in this case). The classification report provides a summary of these metrics, which can help us understand how well the model is performing in terms of correctly classifying high performers and low performers.
#print(confusion_matrix(Y_test, y_pred)) #Helps us see which predictions were correct and which were incorrect. It shows the number of true positives (correctly predicted high performers), true negatives (correctly predicted low performers), false positives (incorrectly predicted high performers), and false negatives (incorrectly predicted low performers). This can help us understand the types of errors the model is making and where it might need improvement.

#Lets see which feature the model relied on the most to make its predictions 
importance = pd.DataFrame({
    'feature': X.columns,
    'importance': model.feature_importances_
}).sort_values(by='importance', ascending=False).round(3)#This creates a new dataframe called importance that contains the feature names and their corresponding importance scores as determined by the random forest model. The dataframe is then sorted in descending order based on the importance scores, and the scores are rounded to three decimal places for better readability.
#print(importance)

plt.figure(figsize=(10, 6))
sns.barplot(x='importance', 
            y='feature', 
            data=importance,
            palette='viridis'
            )
plt.title('Feature Importance in Random Forest Model')
plt.xlabel('Importance Score')
plt.ylabel('Feature')
plt.tight_layout()
plt.savefig('outputs/feature_importance.png', dpi = 150) #Saves the feature importance plot in the outputs folder
#plt.show()

#Saving the model
joblib.dump(model, 'model.pkl')
joblib.dump(X.columns.tolist(), 'model_features.pkl')
print("Model saved to model.pkl")
print("Feature names saved to model_features.pkl")