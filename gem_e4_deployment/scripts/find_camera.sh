#!/bin/bash

###############################################################################
# Find Camera Topics - Diagnostic Script for GEM E4
###############################################################################

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}============================================================${NC}"
echo -e "${BLUE}         Camera Topic Finder for GEM E4${NC}"
echo -e "${BLUE}============================================================${NC}"
echo ""

# Check if ROS2 is sourced
if [ -z "$ROS_DISTRO" ]; then
    echo -e "${RED}Error: ROS2 environment not sourced!${NC}"
    echo -e "${YELLOW}Run: source /opt/ros/<distro>/setup.bash${NC}"
    exit 1
fi

echo -e "${GREEN}ROS2 Distribution: $ROS_DISTRO${NC}"
echo ""

# Check running nodes
echo -e "${YELLOW}Checking running ROS2 nodes...${NC}"
NODES=$(ros2 node list 2>/dev/null)
if [ -z "$NODES" ]; then
    echo -e "${RED}✗ No ROS2 nodes are running!${NC}"
    echo ""
    echo -e "${YELLOW}Start the ZED camera node first:${NC}"
    echo -e "  ros2 launch zed_wrapper zed.launch.py"
    echo -e "  or"
    echo -e "  ros2 launch zed_wrapper zed2.launch.py"
    echo -e "  or"
    echo -e "  ros2 launch zed_wrapper zed2i.launch.py"
    exit 1
else
    echo -e "${GREEN}✓ Found running nodes:${NC}"
    echo "$NODES" | while read -r node; do
        echo "  - $node"
    done
    echo ""
fi

# Check for ZED nodes
echo -e "${YELLOW}Checking for ZED camera nodes...${NC}"
ZED_NODES=$(ros2 node list 2>/dev/null | grep -i zed)
if [ -z "$ZED_NODES" ]; then
    echo -e "${RED}✗ No ZED camera nodes found!${NC}"
    echo ""
    echo -e "${YELLOW}Available nodes:${NC}"
    ros2 node list
    echo ""
    echo -e "${YELLOW}Is the ZED camera node running?${NC}"
    echo -e "Start it with: ${BLUE}ros2 launch zed_wrapper zed.launch.py${NC}"
else
    echo -e "${GREEN}✓ Found ZED nodes:${NC}"
    echo "$ZED_NODES" | while read -r node; do
        echo "  - $node"
    done
    echo ""
fi

# Find all image topics
echo -e "${YELLOW}Searching for image topics...${NC}"
IMAGE_TOPICS=$(ros2 topic list 2>/dev/null | grep -i image)

if [ -z "$IMAGE_TOPICS" ]; then
    echo -e "${RED}✗ No image topics found!${NC}"
    echo ""
    echo -e "${YELLOW}All available topics:${NC}"
    ros2 topic list
    exit 1
else
    echo -e "${GREEN}✓ Found image topics:${NC}"
    echo ""
    
    # Analyze each image topic
    echo "$IMAGE_TOPICS" | while read -r topic; do
        echo -e "${BLUE}Topic: $topic${NC}"
        
        # Get topic type
        TOPIC_TYPE=$(ros2 topic info "$topic" 2>/dev/null | grep "Type:" | awk '{print $2}')
        echo "  Type: $TOPIC_TYPE"
        
        # Get publisher count
        PUB_COUNT=$(ros2 topic info "$topic" 2>/dev/null | grep "Publisher count:" | awk '{print $3}')
        echo "  Publishers: $PUB_COUNT"
        
        # Check if topic is being published (timeout after 2 seconds)
        echo -n "  Publishing: "
        timeout 2s ros2 topic hz "$topic" 2>/dev/null >/dev/null
        if [ $? -eq 0 ]; then
            RATE=$(timeout 3s ros2 topic hz "$topic" 2>&1 | grep "average rate" | awk '{print $3}')
            if [ -n "$RATE" ]; then
                echo -e "${GREEN}YES (${RATE} Hz)${NC}"
            else
                echo -e "${GREEN}YES${NC}"
            fi
        else
            echo -e "${RED}NO${NC}"
        fi
        echo ""
    done
fi

# Check for ZED-specific topics
echo -e "${YELLOW}Searching for ZED-specific topics...${NC}"
ZED_TOPICS=$(ros2 topic list 2>/dev/null | grep -i zed)

if [ -z "$ZED_TOPICS" ]; then
    echo -e "${RED}✗ No ZED topics found!${NC}"
else
    echo -e "${GREEN}✓ Found ZED topics:${NC}"
    echo "$ZED_TOPICS" | while read -r topic; do
        echo "  - $topic"
    done
fi

echo ""
echo -e "${BLUE}============================================================${NC}"
echo -e "${YELLOW}Recommendations:${NC}"
echo ""

# Suggest which topic to use
BEST_TOPIC=""
for topic in /zed_node/rgb_raw/image /zed_node/rgb/image_raw /zed/zed_node/rgb/image_rect_color /zed2/zed_node/rgb/image_rect_color /camera/image_raw; do
    if echo "$IMAGE_TOPICS" | grep -q "^$topic$"; then
        BEST_TOPIC="$topic"
        break
    fi
done

if [ -n "$BEST_TOPIC" ]; then
    echo -e "${GREEN}✓ Recommended camera topic:${NC}"
    echo -e "  ${BLUE}$BEST_TOPIC${NC}"
    echo ""
    echo -e "${YELLOW}Test with:${NC}"
    echo -e "  python3 test_zed_camera.py --topic $BEST_TOPIC"
    echo ""
    echo -e "${YELLOW}Or update the detector:${NC}"
    echo -e "  ros2 run gem_e4_detector detector --camera-topic $BEST_TOPIC"
else
    echo -e "${YELLOW}Could not automatically determine the best topic.${NC}"
    echo -e "Please check the topics listed above and choose one that:"
    echo "  1. Contains 'image' in the name"
    echo "  2. Is actively publishing (has a rate)"
    echo "  3. Has type 'sensor_msgs/msg/Image'"
fi

echo -e "${BLUE}============================================================${NC}"