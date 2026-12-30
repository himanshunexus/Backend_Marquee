const player = document.querySelector('.player');
const world = document.querySelector('.world');

let playerX = 100;
let playerY = 0; // Height above ground
let velocityY = 0;

const gravity = 0.6;
const jumpPower = 12;
const groundLevel = 0;

let moveRight = false;
let moveLeft = false;
let isGrounded = true;

// Key down handlers
document.addEventListener('keydown', (event) => {
    if (event.key === 'ArrowRight' || event.key === 'd') moveRight = true;
    if (event.key === 'ArrowLeft' || event.key === 'a') moveLeft = true;
    
    // Jump with Spacebar, Up Arrow, or 'w'
    if ((event.key === ' ' || event.key === 'ArrowUp' || event.key === 'w') && isGrounded) {
        velocityY = jumpPower;
        isGrounded = false;
    }
});

// Key up handlers
document.addEventListener('keyup', (event) => {
    if (event.key === 'ArrowRight' || event.key === 'd') moveRight = false;
    if (event.key === 'ArrowLeft' || event.key === 'a') moveLeft = false;
});

function gameLoop() {
    const speed = 5;

    // front and back movement horizontally
    if (moveRight) playerX += speed;
    if (moveLeft && playerX > 0) playerX -= speed;

    // Apply Gravity and Jump Then apply it to playerY
    playerY += velocityY;
    
    if (!isGrounded) {
        velocityY -= gravity; // when player is in the air, gravity pulls them down
    }

    if (playerY <= groundLevel) {
        playerY = groundLevel;
        velocityY = 0;
        isGrounded = true;
    }

    let worldX = 0;
    if (playerX > 400) {
        worldX = -(playerX - 400);
        if (worldX < -3000) worldX = -3000;
    }

    player.style.left = playerX + 'px';
    player.style.bottom = (70 + playerY) + 'px';
    world.style.left = worldX + 'px';

    requestAnimationFrame(gameLoop);
}

gameLoop();