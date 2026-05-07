from math import floor # Used to calculate coordinates
import random as rand # A randomizer allowing us to mess the original picture and create the initial puzzle.
import numpy as np # Allow matrix and array creation/modification
import matplotlib.pyplot as plt # Allow us to plot the results
import time # Allow us to count the current time require for the algorithm to proceed.

def mtaq_to_taq(m_taquin):
    taquin = np.zeros(25,int)
    for ii in range(0,5):
        for jj in range(0,5):
            taquin[ii + 5*jj] = m_taquin[jj, ii]
    return taquin

# m_taquin_to_taquin : conversion from matrix (m_taquin) to array (taquin). Can be resolved using numpy innate functions.
#--------------------------------------------
# taquin_to_m_taquin : conversion from array (taquin) to matrix (m_taquin). Can be resolved using numpy innate functions
def taq_to_mtaq(taquin):
    m_taquin = np.zeros([5,5],int)
    for ii in range(0,5):
        for jj in range(0,5):
            m_taquin[jj,ii] = taquin[ii+5*jj]
    return m_taquin
#--------------------------------------------

# calculating the sum of the euclidian distance between a tiles and its original position. Used to calculate the energy.
def calc_edist(taquin_ref, taquin) :
    edist = 0
    pos_refx : int
    pos_refy : int
    posx : int
    posy : int
    # kk starts at 1, the (0,0) tiles is free to move and will always be in the right places if all the other tiles are in their original position.
    for kk in range(1,25):
        for ii in range(0,25):
            if taquin_ref[ii] == kk :
                pos_refx = ii%5
                pos_refy = floor(ii/5)
                break
        for ii in range(0,25):
            if taquin[ii] == kk :
                posx = ii%5
                posy = floor(ii/5)
                break
        edist = edist+abs(pos_refx-posx)+abs(pos_refy-posy)
    return edist
#--------------------------------------------

# Move a tile (the expected (0,0) 'empty' tile) from its 'pos_o' along a 'taquin_path', return the resulting puzzle after movements.
def pathwalk(m_taquin,pos_o,taquin_path) :
    temp_taquin = m_taquin.copy()
    temp_pos_o = pos_o.copy()
    for ii in range(0,len(taquin_path)) :
        if taquin_path[ii] == 1 : #SOUTH
            temp_taquin[temp_pos_o[0]][temp_pos_o[1]] = temp_taquin[temp_pos_o[0]+1,temp_pos_o[1]]
            temp_taquin[temp_pos_o[0]+1,temp_pos_o[1]] = 0
            temp_pos_o[0] = temp_pos_o[0]+1
            temp_pos_o[1] = temp_pos_o[1]
        elif taquin_path[ii] == 2 : #NORTH
            temp_taquin[temp_pos_o[0]][temp_pos_o[1]] = temp_taquin[temp_pos_o[0]-1,temp_pos_o[1]]
            temp_taquin[temp_pos_o[0]-1,temp_pos_o[1]] = 0
            temp_pos_o[0] = temp_pos_o[0]- 1
            temp_pos_o[1] = temp_pos_o[1]
        elif taquin_path[ii] == 3 : #EAST
            temp_taquin[temp_pos_o[0]][temp_pos_o[1]] = temp_taquin[temp_pos_o[0],temp_pos_o[1]+1]
            temp_taquin[temp_pos_o[0],temp_pos_o[1]+1] = 0
            temp_pos_o[0] = temp_pos_o[0]
            temp_pos_o[1] = temp_pos_o[1]+1
        elif taquin_path[ii] == 4 : #WEST
            temp_taquin[temp_pos_o[0]][temp_pos_o[1]] = temp_taquin[temp_pos_o[0],temp_pos_o[1]-1]
            temp_taquin[temp_pos_o[0],temp_pos_o[1]-1] = 0
            temp_pos_o[0] = temp_pos_o[0]
            temp_pos_o[1] = temp_pos_o[1]-1
        else : print('error in pathwalk : path number is not allowed, illegal move !')
    return temp_taquin
#---------------------------------------------

# find the free 'empty' tile (0,0) found in matrix and array by the value 0
def findposo(m_taquin):
    pos_o = np.zeros(2,int)
    for ii in range(0,5):
        for jj in range(0,5):
            if m_taquin[ii,jj]==0 :
                pos_o[0]=ii
                pos_o[1]=jj
                return pos_o
    return('error, could not find pos_o')
#---------------------------------------------

# a function allowing us to check if a path is allowed : does the position of the tile, if moved around, go outside the dimension of the puzzle ?
# it is used with the randomizer which is blind to the puzzle dimensions.
def checkpathallow(pos_o,taquin_path) :
    temp_pos_o = pos_o.copy()
    for ii in range(0,len(taquin_path)) :
        if taquin_path[ii] == 1 :  # SOUTH
            if temp_pos_o[0] +1 > 4 : return False
            temp_pos_o[0] = temp_pos_o[0]+1
        elif taquin_path[ii] == 2 :  # NORTH
            if temp_pos_o[0] - 1 < 0: return False
            temp_pos_o[0] = temp_pos_o[0] - 1
        elif taquin_path[ii] == 3:  # EAST
            if temp_pos_o[1] + 1 > 4: return False
            temp_pos_o[1] = temp_pos_o[1] + 1
        elif taquin_path[ii] == 4 :  # WEST
            if temp_pos_o[1] - 1 < 0: return False
            temp_pos_o[1] = temp_pos_o[1] - 1
    return True
#---------------------------------------------

# The random walking function. create array of random movement of size 'walkrange' by moving the (0,0) empty tile from its original 'pos_o' position.
# The function check if the next move is allowed before making the displacement.
# Can definitely use some optimization and cleaning
def randomwalk(pos_o,walkrange):
    randomwalk_array = np.zeros(walkrange, int)
    rose = []
    #checking which move is allowed for the first one
    if checkpathallow(pos_o,[1]) :
        rose = rose + [1]
    if checkpathallow(pos_o,[2]) :
        rose = rose + [2]
    if checkpathallow(pos_o,[3]) :
        rose = rose + [3]
    if checkpathallow(pos_o,[4]) :
         rose = rose + [4]

    #randomly choose a movement from the allowed displacements.
    randnumber: int = round((len(rose) - 1) * rand.random())
    randomwalk_array[0] = rose[randnumber]

    #Until we have an array of random move with the defined size...
    for ii in range(1,walkrange):
        # checking the last move, so as to avoid cancelling this previous move.
        # once the previous move is known, checking wich remaining move is allowed

        if randomwalk_array[ii - 1] == 1: # IS THE PREVIOUS MOVE SOUTH ?
            rose = []
            randomwalk_array[ii] = 1 # Move South again
            if checkpathallow(pos_o,randomwalk_array):
                rose = rose + [1]
            randomwalk_array[ii] = 3 # Move East
            if checkpathallow(pos_o,randomwalk_array):
                rose = rose + [3]
            randomwalk_array[ii] = 4 # Move West
            if checkpathallow(pos_o,randomwalk_array):
                rose = rose + [4]
            randnumber: int = round((len(rose)-1) * rand.random())
            randomwalk_array[ii] = rose[randnumber]

        if randomwalk_array[ii - 1] == 2: # IS THE PREVIOUS MOVE NORTH ?
            rose = []
            randomwalk_array[ii] = 2 # Move North again
            if checkpathallow(pos_o,randomwalk_array):
                rose = rose + [2]
            randomwalk_array[ii] = 3 # Move East
            if checkpathallow(pos_o,randomwalk_array):
                rose = rose + [3]
            randomwalk_array[ii] = 4 # Move West
            if checkpathallow(pos_o,randomwalk_array):
                rose = rose + [4]
            randnumber: int = round((len(rose)-1) * rand.random())
            randomwalk_array[ii] = rose[randnumber]

        if randomwalk_array[ii - 1] == 3: # IS THE PREVIOUS MOVE EAST ?
            rose = []
            randomwalk_array[ii] = 1 # Move South
            if checkpathallow(pos_o,randomwalk_array):
                rose = rose + [1]
            randomwalk_array[ii] = 2 # Move North
            if checkpathallow(pos_o,randomwalk_array):
                rose = rose + [2]
            randomwalk_array[ii] = 3 # Move East again
            if checkpathallow(pos_o,randomwalk_array):
                rose = rose + [3]
            randnumber: int = round((len(rose)-1) * rand.random())
            randomwalk_array[ii] = rose[randnumber]

        if randomwalk_array[ii - 1] == 4: #IS THE PREVIOUS MOVE WEST ?
            rose = []
            randomwalk_array[ii] = 1 # Move South
            if checkpathallow(pos_o,randomwalk_array):
                rose = rose + [1]
            randomwalk_array[ii] = 2 # Move North
            if checkpathallow(pos_o,randomwalk_array):
                rose = rose + [2]
            randomwalk_array[ii] = 4 # Move West again
            if checkpathallow(pos_o,randomwalk_array):
                rose = rose + [4]
            randnumber: int = round((len(rose)-1) * rand.random())
            randomwalk_array[ii] = rose[randnumber]
    return randomwalk_array
#---------------------------------------------

# Similar to the random walking function. This function is used to create the pathes to check for the algorithm.
# Starting from an old path 'oldpath' and the original position of the 'empty' tile (0,0) at 'pos_o'
# The function check the allowed path and avoid cancelling the previous move. It then add new potentials pathes
# This is the equivalent of going a level deeper in the decision tree.
def pathmaking(pos_o,oldpath):
    lastpoint = oldpath[len(oldpath)-1]
    newpathtotal = []
    if lastpoint == 1: #Last move was south ?
        rose = []
        newpath = oldpath + [1] #Can we go south again ?
        if checkpathallow(pos_o, newpath):
            rose = rose + [1]
        newpath = oldpath + [3] # Can we go East ?
        if checkpathallow(pos_o, newpath):
            rose = rose + [3]
        newpath = oldpath + [4] # Can we go West ?
        if checkpathallow(pos_o, newpath):
            rose = rose + [4]
        for ii in range(0,len(rose)):
            tempnewpath = oldpath + [rose[ii]]
            newpathtotal = newpathtotal + [tempnewpath]

    if lastpoint == 2: #Last move was north ?
        rose = []
        newpath = oldpath + [2] #Can we go North again ?
        if checkpathallow(pos_o, newpath):
            rose = rose + [2]
        newpath = oldpath + [3] #Can we go East ?
        if checkpathallow(pos_o, newpath):
            rose = rose + [3]
        newpath = oldpath + [4] #Can we go West ?
        if checkpathallow(pos_o, newpath):
            rose = rose + [4]
        for ii in range(0,len(rose)):
            tempnewpath = oldpath + [rose[ii]]
            newpathtotal = newpathtotal + [tempnewpath]

    if lastpoint == 3: # Last move was East ?
        rose = []
        newpath = oldpath + [1] #Can we go South ?
        if checkpathallow(pos_o, newpath):
            rose = rose + [1]
        newpath = oldpath + [2] #Can we go North ?
        if checkpathallow(pos_o, newpath):
            rose = rose + [2]
        newpath = oldpath + [3] #Can we go East again ?
        if checkpathallow(pos_o, newpath):
            rose = rose + [3]
        for ii in range(0,len(rose)):
            tempnewpath = oldpath + [rose[ii]]
            newpathtotal = newpathtotal + [tempnewpath]

    if lastpoint == 4: #Last move was West ?
        rose = []
        newpath = oldpath + [1] #Can we go South ?
        if checkpathallow(pos_o, newpath):
            rose = rose + [1]
        newpath = oldpath + [2] #Can we go North ?
        if checkpathallow(pos_o, newpath):
            rose = rose + [2]
        newpath = oldpath + [4] #Can we go West again ?
        if checkpathallow(pos_o, newpath):
            rose = rose + [4]
        for ii in range(0,len(rose)):
            tempnewpath = oldpath + [rose[ii]]
            newpathtotal = newpathtotal + [tempnewpath]
    return newpathtotal
#-------------------------------------------------------------------

def imrecombine(taquin,imglist) :
    totim = np.zeros([5*64,5*64])
    for ii in range(0,25) :
        totim[64*(ii%5):64*(ii%5)+64,64*floor(ii/5):64*floor(ii/5)+64] = imglist[taquin[ii]]
    return totim