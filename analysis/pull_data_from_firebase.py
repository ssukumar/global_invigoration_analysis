# -*- coding: utf-8 -*-

import csv
import firebase_admin
from firebase_admin import credentials, firestore, storage
import os
import pandas as pd

def subjcsvread(subjects, csvFileName, db, collection):
    subjectList = []
    for subj in subjects:

        try:
            docs = db.collection(collection).where(u'id', u'==',subj).stream()

            for doc in docs:
                fields = doc.to_dict()
                info = (fields.get('sessionStart'), fields.get('workerId'), fields.get('age'), fields.get('handedness'), fields.get('ethnicity'), fields.get('race'), fields.get('returner'), fields.get('gender'), fields.get('systemInfo'))
                subjectList.append(info)
        except:
            print(subj + "doesn't exist!")
            continue

    return subjectList

def getSubjectData(subjects, csvFileName, db, collection):

    subjectList = subjcsvread(subjects, csvFileName, db, collection)

    #Set up file to write to
    file = open(csvFileName, 'w')
    writer = csv.writer(file)
    header = ('StartTime', 'Subject ID','Age', 'Handedness', 'Ethnicity', 'Race', 'Returner', 'Sex', 'Browsertype')
    writer.writerow(header)
    writer.writerows(subjectList)
    file.close()

def addSubjectData(subjects, csvFileName, db, collection):
    subjectList = subjcsvread(subjects, csvFileName, db, collection)

    #Set up file to write to
    file = open(csvFileName, 'a')
    writer = csv.writer(file)
    writer.writerows(subjectList)
    file.close()


def trialcsvread(collection, numBlocks, numRoundsInBlock, numReachesInRound, subjects, csvFileName, db):
    #Create array with complete set of id's in database
    #Comment out this portion if you are not using 'id' as your field
    # ids = []
    # subjs = []
    # for subj in subjects:
    #   i=int(numRoundsInBlock/1)
    #   for m in range(1, numBlocks+1):
    #     for n in range(1,i+1):
    #         for k in range(1, numReachesInRound+1):
    #
    #             ids.append(subj + '_block' + str(m)+ '_round' + str(n) + '_reach' + str(k)) # for reach trials
    #             subjs.append(subj)
    #             # print(ids)
    #         ids.append(subj + '_block' + str(m)+ '_round' + str(n)) # for keytap trials
    
    #Create array with complete set of id's in database
    trials = []
    for trialID in subjects:
        # print("id : " + trialID)
        docs = db.collection(collection).where(u'participantId', u'==', trialID).stream()

        for doc in docs:
            print(trialID)
            fields = doc.to_dict()
            subject = fields.get('participantId')
            block = fields.get('block')
            startTime = fields.get('sessionStartTime')
            environment = fields.get('environment')
            rounds = fields.get('round')
            reachNumber = fields.get('reachNumber')
            reward = fields.get('rewardValue')
            startWall = fields.get('startWall')
            endWall = fields.get('endWall')
            score = fields.get('currScore')
            events = fields.get('eventArray')
            gamestate = fields.get('gameStateArray')
            keypressTimes = fields.get('keyPressTimestampArray')
            keytapIndex = fields.get('keytapNumberArray')
            keytapValue = fields.get('keytapValueArray')
            reachTimestamp = fields.get('reachTimestampArray')
            posX = fields.get('posXArray')
            posY = fields.get('posYArray')
            
            
            trial = (subject, block, environment, rounds, reward, startTime, reachNumber, startWall, endWall, score, events, gamestate, keypressTimes, keytapIndex, keytapValue, posX, posY, reachTimestamp)

            trials.append(trial)


    return trials


def getTrialData(collection, numBlocks, numRoundsInBlock, numReachesInRound, csvFileName, subjects, db):

    trials = trialcsvread(collection, numBlocks, numRoundsInBlock, numReachesInRound, subjects, csvFileName, db)

    #Set up file to write to
    file = open(csvFileName, 'w')
    writer = csv.writer(file)
    # header = ('Experiment Name', 'subjectID', 'trial', 'block', 'starttime', 'time', 'categoryname', 'score', 'scoretime', 'switchtime', 'travel', 'partshape', 'partshapenum', 'trueshape', 'trueshapenum', 'result', 'totalscore', 'minusscore', 'money' )
    header = ("SubjectID", "block", "environment", "round", "reward", "startTime", "reachNumber", "startWall", "endWall", "score", "eventArray", "gamestate", "keypressTimeStamps", "keytapNumberArray","keytapValueArray", "posX", "posY", "reachTimestamp")
    writer.writerow(header)
    writer.writerows(trials)
    file.close()

def addTrialData(collection, numBlocks, numTrials, csvFileName, subjects, db):

    #Create array with complete set of id's in database
    trials = trialcsvread(collection, numBlocks, numTrials, csvFileName, subjects, db)

    #Set up file to write to

    file = open(csvFileName, 'a')
    writer = csv.writer(file)
    emptyrow = []

    #writer.writerow(emptyrow)
    writer.writerows(trials)
    file.close()


if __name__ == "__main__":

    # Use a service account
    cred = credentials.Certificate('global-invigoration-1e80c-firebase-adminsdk-fbsvc-b3c5ce53ec.json') # **TODO** input your secret key into the certificate
    firebase_admin.initialize_app(cred, {
        'storageBucket': 'global-invigoration-1e80c.firebasestorage.app'
    })
    db = firestore.client()
    # bucket = storage.bucket()
    
    # assign the correct folders
    
    data_folder = os.path.join("..","data")

    subject_dat = pd.read_csv('Subject_info.csv')
    subjects = subject_dat['ID']

    getSubjectData(subjects, 'subj_info.csv', db, 'globalInvigorationSubjects')


    subjects =['yc113', 'yc114']
    
    for subj in subjects:
        print(f"Extracting data for subject : {subj}")
        # getTrialData('Trials',24, 'information/yc217_25.csv', subjects, db)
        getTrialData('globalInvigorationTrials', 4, 30, 50, os.path.join(data_folder, subj+".csv"), [subj], db)
        # getTrialData('globalInvigorationTrials', 1, 5, 5, os.path.join(data_folder, subj+".csv"), [subj], db)
        