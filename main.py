# THIS ALGORITHM IS AN EXERCISE IN CREATING AN HYBRID A* ARTIFICIAL INTELLIGENCE
# IT USE A TILTED PUZZLE GAME AS A TEST. AFTER RANDOMIZATION, THE ALGORITHM TRY TO RESTORE THE TILES IN THEIR ORIGINAL PLACES.
# THE PUZZLE IS A 5X5 GRID AND IS CURRENTLY USING PLOT

#-----------------------------------------------
# POTENTIAL IMPROVEMENT / BUG CHASING

# - the algorithm is probably not optimized for time.
# - the algorithm is definitely not optimized for bug and error chasing.

#------------------------------------------------------
# IMPORTING LIBRARIES
from PIL import Image # Used to import a picture to illustrate the grid
import sys # Forcing interruption of the program when initialization fail
from math import floor # Used to calculate coordinates
import numpy as np # Allow matrix and array creation/modification
import matplotlib.pyplot as plt # Allow us to plot the results
import time # Allow us to count the current time require for the algorithm to proceed.

from importlib import reload

#==========================
#= FUNCTIONS & PROCEDURES =
#==========================
import taquinf
reload(taquinf) #fix from ubunutu bug

#========================================== MAIN ==================================================================

#==============
#= PARAMETERS =
#==============

#walkrange : the amount of random steps made to create the initial problems
#nfailure : the amount of iterations before abandoning the solution's calculation
#cutoffvar : the amount of saved pathes. Every other paths are removed which increase the risk of local minimum but accelerate the process.
#aratio : coeff added to the depth part of energy calculation. Higher ratio mean deeper search are privileged. ! CAN BREAK THE ALGORITHM
#bratio : coeff added to the energy part of energy calculation. Higher ratio mean more surface level search. ! CAN BREAK THE ALGORITHM
#nitershow : the amount of iteration made before reporting the situation.

walkrange = 30
nfailure = 10000
cutoffvar = 800
aratio = 1
bratio = 1
nitershow = 50

#==================
#= INITIALIZATION =
#==================

# IMPORTING THE 25 IMAGES USED FOR THE PUZZLE
imglist = []
for ii in range(0,25) :
    ub = ii%5+1
    ua = floor(ii/5)+1
    uc = str(ub)+str(ua)
    imglist = imglist + [np.asarray(Image.open(f'./img/leotaquet{uc}.jpg'))]

# Giving numbers for each tiles as the first puzzle array, going from 0 to 25
taquin_ref = np.array(list(range(0,25)),int)
# Making the original matrix using previous puzzle array
m_taquin_ref = taquinf.taq_to_mtaq(taquin_ref)
# Using the (0,0) coordinate as the 'free' moving tile.
pos_o = taquinf.findposo(m_taquin_ref)

# pathlist is all the available paths that were checked and calculated.
pathlist = []
# The initial paths that will be checked. Start with all the possible moves of depth 0.
noncalcpathlist = [[1],[2],[3],[4]]

# count of the amount of iterations
niter = 0
# flag used to stop the main loop
end_flag = False

# What are the path already tested, probably not needed as it is not currently used
pathclosed = []

# all the initial energies
etot = 0

#=================
#= RANDOMIZATION =
#=================

# Creating a random path
random_path = taquinf.randomwalk(pos_o,walkrange)

# If, for whatever reason, the path is illegal, stopping the program
if not taquinf.checkpathallow(pos_o,random_path) :
    print('the chosen random path is illegal, exit')
    sys.exit()

# Creating the random matrix using the random walk and then creating the related array
m_taquin_rand = taquinf.pathwalk(m_taquin_ref,pos_o,random_path)
taquin_rand = taquinf.mtaq_to_taq(m_taquin_rand)
#Finding the position of (0,0) in the random matrix, could probably be outside the loop
pos_o_rand = taquinf.findposo(m_taquin_rand)
#making a copy of the random matrix for illustration purpose... probably useless
m_taquin_save = m_taquin_rand.copy()

#Checking if the initial path is allowed
tt = 0
while len(noncalcpathlist) != tt:
    if not taquinf.checkpathallow(pos_o_rand, noncalcpathlist[tt]):
        noncalcpathlist.pop(tt)
    else:
        tt += 1


#==============
#= RESOLUTION =
#==============

# Initizaling time, allowing us to track the time spent in calculation
t = time.time()

while not end_flag :

    #increasing the amount of iterations
    niter += 1
    # creating the energy array with a size equal to the amounts of uncalculated paths. Making High energy as safety
    # potential upgrade, pop the unallowed path from epar and pathlist
    epar = np.ones(len(noncalcpathlist),int)
    # Checking if the non_calculated paths are allowed then calculating their energy
    for mm in range(0,len(noncalcpathlist)):
        if taquinf.checkpathallow(pos_o_rand,noncalcpathlist[mm]) :
            m_taquin_temp = taquinf.pathwalk(m_taquin_save,pos_o_rand,noncalcpathlist[mm]) # Making the result after the walk
            taquin_temp = taquinf.mtaq_to_taq(m_taquin_temp)
            epar[mm] = aratio*(len(noncalcpathlist[mm])-1) + bratio*taquinf.calc_edist(taquin_ref,taquin_temp) #calculating the energy

    pathlist = pathlist + noncalcpathlist #adding the uncalculated paths to all the allowed paths

    # defining the energies
    #e = np.ones(len(pathlist)+len(noncalcpathlist), int) #safety precaution, it should never be used that way. Cleaning possible ?
    if niter == 1 :
        e = epar #energy is only the calculated paths
    else :
        e = np.concatenate((e,epar), dtype = int) #energy is the calculated paths with the older ones

    #If there is too much energy, the 6 weakest paths are removed. Why 6, mostly because only 4 new paths are calculated at each iterations.
    if len(pathlist) > cutoffvar :
        for ii in range(0,6):
            isnotpop = True
            mm = 0
            while isnotpop :
                if e[mm] == max(e):
                    pathlist.pop(mm)
                    e = np.delete(e,mm)
                    isnotpop = False
                mm = mm + 1

    #Finding the path with the lowest energy / the closest to the solution.
    emin = [i for i, val in enumerate(e) if val==min(e)]
    if len(emin)==1 :
        emin = emin[0]
    else :
        #taking the deepest solution first
        emin = emin[len(emin)-1]

    taquin_save = taquinf.mtaq_to_taq(taquinf.pathwalk(m_taquin_rand, pos_o_rand, pathlist[emin]))
    if niter % nitershow == 0:
        print(f'\riteration = {niter}/{nfailure}, iter/s :{round(niter/(time.time()-t))}s, energie ={e[emin]}, pathlist size ={len(pathlist)},  best chain ={len(pathlist[emin])}',end = '', flush=True )

    # If all the tiles are in their places, the algorithm stop
    # else, adding new path by going a level deeper with the best solution

    if taquinf.calc_edist(taquin_ref,taquin_save) == 0 :
        end_flag = True
        pathsave = pathlist[emin]
        print(f'\riteration = {niter}/{nfailure}, iter/s : {round(niter / (time.time() - t))}, energie ={e[emin]}, pathlist size ={len(pathlist)}, best chain ={len(pathlist[emin])}',
              end='', flush=True)
        print('\n Solution found ! Total time elapsed', round((time.time() - t) * 1000) / 1000)
    else :
        noncalcpathlist = taquinf.pathmaking(pos_o_rand,pathlist[emin])
        tt = 0
        while  len(noncalcpathlist) != tt :
            if not taquinf.checkpathallow(pos_o_rand,noncalcpathlist[tt]) :
                noncalcpathlist.pop(tt)
            else :
                tt += 1

        if niter == nfailure:
            end_flag = True
            print(
                f'\riteration = {niter}/{nfailure}, iter/s :{round(niter / (time.time() - t))}, best chain ={len(pathlist[emin])}',
                end='', flush=True)
            print('\n Error : Reaching iterations limit ! Total time elapsed', round((time.time() - t) * 1000) / 1000)

        # if we reach a local minimum and no new path are possible, stopping the algorithm.
        if len(noncalcpathlist) == 0:
            end_flag = True
            print(f'\riteration = {niter}/{nfailure}, iter/s :{round(niter / (time.time() - t))}, energie ={e[emin]}, pathlist size ={len(pathlist)}, best chain ={len(pathlist[emin])}',
                  end='', flush=True)
            print('\n Error : no new path found ! Total time elapsed', round((time.time() - t) * 1000) / 1000)


        pathclosed = pathclosed + [pathlist[emin]] # adding the best solution to the closed pathes.
        pathlist.pop(emin) #normalement, toujours au même endroit
        e = np.delete(e, emin) # removing the best energy from all the calculated energy

    # If the algorithm reached the maximum amount of iteration, stopping with the "best" solution


#============================== END OF MAIN LOOP ========================================

#===========
#= DRAWING =
#===========
fig, ax = plt.subplots(1,3)
ax[0].axis('off')
ax[1].axis('off')
ax[2].axis('off')
ax[0].set_xlabel('Original_image')
ax[1].set_xlabel('Randomized_image')
ax[2].set_xlabel('Algorithm_result')
ax[0].imshow(taquinf.imrecombine(taquin_ref,imglist),cmap='gray')
ax[1].imshow(taquinf.imrecombine(taquin_rand,imglist),cmap='gray')
ax[2].imshow(taquinf.imrecombine(taquin_save,imglist),cmap='gray')
plt.savefig('taquin.png', bbox_inches='tight')
fig.show()